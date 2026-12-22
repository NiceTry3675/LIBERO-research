"""Depth candidates (run-time: heightmap from depth + robot body; blob extraction re-implemented without cv2)
and offline identity labels (segmentation, used ONLY for scoring)."""
import json, re, math
from pathlib import Path
import numpy as np
from scipy import ndimage
from branchlab.rtscene import heightmap, capture, robot_model
from branchlab.rtscene.heightmap import CELL, X_RANGE, Y_RANGE, _cells, grid_shape, BODY_Y
from branchlab.rtscene.geometry import backproject, height_above
from branchlab.rtscene.labels import entity_names, ROBOT_PATTERNS

BOXES = robot_model.load()
RAISED, MIN_AREA = 0.5, 4.0
SCENE_NAMES = {'', 'ground', 'wall', 'table', 'head_camera', 'front_camera', 'observer_camera', 'world_camera1',
               'agent_camera', 'top_camera', 'left_camera', 'right_camera'}


def blobs(hm):
    """Run-time candidates: raised connected regions of the height map (same rule as rtscene.blobs.extract)."""
    H = hm.height
    up = np.nan_to_num(H, nan=-1.0) > RAISED
    up = ndimage.binary_opening(up, structure=np.ones((2, 2)))
    lab, n = ndimage.label(up, structure=np.ones((3, 3)))
    X, Y = hm.world_xy()
    robot_dist = ndimage.distance_transform_edt(~hm.robot) * CELL if hm.robot.any() else np.full(H.shape, np.inf)
    unknown = ~np.isfinite(H)
    out = []
    for k in range(1, n + 1):
        iy, ix = np.nonzero(lab == k)
        area = len(iy) * CELL * CELL
        if area < MIN_AREA:
            continue
        xs, ys = X[iy, ix], Y[iy, ix]
        h = np.nan_to_num(H[iy, ix], nan=0.0)
        P = np.stack([xs - xs.mean(), ys - ys.mean()], 1)
        ev, evec = np.linalg.eigh(np.cov(P.T) if len(P) > 2 else np.eye(2))
        proj = P @ evec
        ext = np.ptp(proj, axis=0) + CELL
        mask = lab == k
        ring = ndimage.binary_dilation(mask, structure=np.ones((3, 3))) & ~mask
        out.append(dict(id=len(out) + 1, cx=float(xs.mean()), cy=float(ys.mean()), area=float(area),
                        length=float(ext.max()), width=float(ext.min()), h95=float(np.percentile(h, 95)),
                        robot_gap=float(robot_dist[iy, ix].min()),
                        unknown_edge=float(unknown[ring].mean()) if ring.any() else 0.0,
                        iy=iy.astype(np.int16), ix=ix.astype(np.int16)))
    return out


def seg_cells(cap, ep, hm):
    """OFFLINE: per height-map cell, the segmentation id of the point that gave its height (top camera, then agent)."""
    ny, nx = grid_shape()
    segmap = np.zeros((ny, nx), dtype=np.int32)
    best = np.full((ny, nx), -np.inf)
    seg_all = np.load(ep.dir / 'captures.npz')
    for cam, code in (('top_camera', 1), ('agent_camera', 2)):
        P, valid = backproject(cap.depth(cam), cap.K(cam), cap.E(cam))
        seg = seg_all[f'{cam}_seg'][cap.idx]
        h = height_above(P.reshape(-1, 3), hm.plane).reshape(P.shape[:2])
        sel = valid & (h > -3.0)
        pts, hs, sg = P[sel], h[sel], seg[sel]
        iy, ix, ok = _cells(pts)
        iy, ix, hs, sg = iy[ok], ix[ok], hs[ok], sg[ok]
        take = hm.source[iy, ix] == code
        iy, ix, hs, sg = iy[take], ix[take], hs[take], sg[take]
        order = np.argsort(hs)
        segmap[iy[order], ix[order]] = sg[order]
    return segmap


def object_centres(cap, ep, names):
    """OFFLINE: every non-robot, non-scene entity visible in the top camera above the table -> xy centre (cm),
    using the top camera's 3-D points (top-surface centre)."""
    seg = np.load(ep.dir / 'captures.npz')['top_camera_seg'][cap.idx]
    P, valid = backproject(cap.depth('top_camera'), cap.K('top_camera'), cap.E('top_camera'))
    above = valid & (P[..., 2] > cap.table_z + 0.3)
    out = {}
    for sid in np.unique(seg[above]):
        nm = names.get(int(sid), '')
        if nm in SCENE_NAMES or ROBOT_PATTERNS.match(nm) or re.search(r'(wheel|castor|link\d*)$', nm or ''):
            continue
        m = above & (seg == sid)
        if m.sum() < 15:
            continue
        out[int(sid)] = dict(name=nm, x=float(P[m][:, 0].mean()), y=float(P[m][:, 1].mean()), n=int(m.sum()))
    return out
