"""Utilities to spawn a pure-primitive staircase in CoppeliaSim."""

STAIR_START_X = 0.45
STEP_DEPTH = 0.22
STEP_WIDTH = 1.20
STEP_RISE = 0.018
NUM_STEPS = 10


def stair_surface_height(x):
    """Return expected floor/stair Z height at world X coordinate."""
    if x < STAIR_START_X - 0.5 * STEP_DEPTH:
        return 0.0
    idx = int((x - (STAIR_START_X - 0.5 * STEP_DEPTH)) // STEP_DEPTH)
    idx = max(0, min(idx, NUM_STEPS - 1))
    return (idx + 1) * STEP_RISE


def ensure_stairs(sim):
    """Create static respondable stair cuboids in CoppeliaSim if not already present."""
    if sim.getObject('/stair_1', {'noError': True}) != -1:
        return

    for i in range(NUM_STEPS):
        h_total = (i + 1) * STEP_RISE
        x_pos = STAIR_START_X + i * STEP_DEPTH
        z_pos = h_total * 0.5

        handle = sim.createPrimitiveShape(
            sim.primitiveshape_cuboid,
            [STEP_DEPTH, STEP_WIDTH, h_total],
            0,
        )
        sim.setObjectAlias(handle, f'stair_{i + 1}')
        sim.setObjectPosition(handle, -1, [x_pos, 0.0, z_pos])
        sim.setObjectInt32Param(handle, sim.shapeintparam_static, 1)
        sim.setObjectInt32Param(handle, sim.shapeintparam_respondable, 1)
        sim.setObjectInt32Param(handle, sim.shapeintparam_respondable_mask, 0xFFFF)
        # Light wood/stone tint for visual clarity
        shade = 0.55 + 0.03 * (i % 2)
        sim.setShapeColor(handle, None, sim.colorcomponent_ambient_diffuse, [shade, shade * 0.85, shade * 0.7])
