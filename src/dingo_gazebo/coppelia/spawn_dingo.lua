sim = require('sim')
simURDF = require('simURDF')

local urdfPath = '/tmp/dingo_coppelia.urdf'

-- Import URDF (single-argument call for CoppeliaSim V4.11)
local modelName, handles = simURDF.import(urdfPath)
print('[dingo_coppelia] Imported model:', modelName)

local baseHandle = (handles and handles[1]) or sim.getObject('/base_link', {noError = true})
if baseHandle ~= -1 then
    -- Disable intra-model self-collision (bits 0-7 = 0) while keeping global collision with Floor (bits 8-15 = FF)
    local shapes = sim.getObjectsInTree(baseHandle, sim.sceneobject_shape, 0)
    for _, s in ipairs(shapes) do
        if sim.getObjectInt32Param(s, sim.shapeintparam_respondable) ~= 0 then
            sim.setObjectInt32Param(s, sim.shapeintparam_respondable_mask, 0xFF00)
        end
    end
    sim.setObjectPosition(baseHandle, -1, {0.0, 0.0, 0.25})
    sim.setObjectOrientation(baseHandle, -1, {0.0, 0.0, 0.0})
    print('[dingo_coppelia] Positioned root at (0, 0, 0.25)')
end

local restAngles = {
    FR_theta1 = 0.0,    FR_theta2 = 0.9282, FR_theta3 = -0.2813,
    FL_theta1 = 0.0,    FL_theta2 = 0.9282, FL_theta3 = -0.2813,
    RR_theta1 = 0.0,    RR_theta2 = 0.7257, RR_theta3 = -0.3407,
    RL_theta1 = 0.0,    RL_theta2 = 0.7257, RL_theta3 = -0.3407,
}

local jointOrder = {
    'FR_theta1', 'FR_theta2', 'FR_theta3',
    'FL_theta1', 'FL_theta2', 'FL_theta3',
    'RR_theta1', 'RR_theta2', 'RR_theta3',
    'RL_theta1', 'RL_theta2', 'RL_theta3',
}

local jointHandles = {}
for _, jName in ipairs(jointOrder) do
    local h = sim.getObject('/' .. jName, {noError = true})
    if h ~= -1 then
        sim.setObjectInt32Param(h, sim.jointintparam_dynctrlmode, sim.jointdynctrl_position)
        local q = restAngles[jName]
        sim.setJointPosition(h, q)
        sim.setJointTargetPosition(h, q)
        jointHandles[jName] = h
    else
        print('[dingo_coppelia] Warning: joint not found:', jName)
    end
end

-- Attach a customization/child script or ROS 2 subscriber if simROS2 is available
local ok, simROS2 = pcall(require, 'simROS2')
if ok and simROS2 then
    print('[dingo_coppelia] simROS2 loaded; subscribing to /dingo_position_controller/commands')
    function onDingoCmd(msg)
        if msg and msg.data and #msg.data == 12 then
            for i, jName in ipairs(jointOrder) do
                local h = jointHandles[jName]
                if h then
                    sim.setJointTargetPosition(h, msg.data[i])
                end
            end
        end
    end
    _G.onDingoCmd = onDingoCmd
    simROS2.createSubscription('/dingo_position_controller/commands', 'std_msgs/msg/Float64MultiArray', 'onDingoCmd')
else
    print('[dingo_coppelia] simROS2 not active; standing pose set statically.')
end

sim.startSimulation()
