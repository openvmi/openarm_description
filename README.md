# Robot Description files for OpenArm

This package contains description files to generate OpenArm URDFs (Universal Robot Description Files). It supports OpenArm 2.0 by default and keeps OpenArm 1.0 presets for compatibility. See the [description documentation](https://docs.openarm.dev/api-reference/description/) for details.

## OpenArm 2.0

After building and sourcing the ROS 2 workspace, launch the default bimanual OpenArm 2.0 model with:

```bash
ros2 launch openarm_description display_openarm.launch.py
```

Select another configuration with `robot_preset`, for example:

```bash
ros2 launch openarm_description display_openarm.launch.py robot_preset:=oy_single
```

The display launch defaults to `v2/oy_bimanual` for this robot's OY motors. This preset includes both 2.0 arms, rotating pinch grippers, and their built-in cameras. Set `bimanual:=false` to preview `v2/oy_single`. The shipped 2.0 presets are the six `v2/oy_*` variants for bimanual or single arm with pinch gripper, RoHand, or no end effector. Cell, mobile platform, generic motor, and ZED examples are excluded from this OY package.

The `v2/oy_*` presets use the existing `openarm_hardware/OpenArm_oyHW` plugin for both real and fake OY hardware. The display launch defaults to `ros2_control:=false` and needs no hardware plugin.

The added `assets/common` files assemble components into a URDF. The `assets/arm/openarm_v2.0`, `assets/body/v2.0`, `assets/end_effector/pinch_gripper`, and `assets/sensor/b0495` directories provide the meshes and configuration used by the default OY model. `assets/end_effector/rohand` serves the optional RoHand presets. The `assets/arm/openarm_v1.0`, `assets/body/v1.0`, and `assets/end_effector/parallel_link` directories serve the optional `v1/*` preview presets; the original 1.0 `urdf/robot/oy.urdf.xacro` remains available to the existing bringup. `test` checks preset expansion, mesh paths, and control interfaces; `scripts` supplies preview configuration.

The existing OY bringup can select the 2.0 description with `description_file:=oy_v20.urdf.xacro`; its original `oy.urdf.xacro` remains the 1.0 model. The seven arm joint names and OY hardware plugin are retained. The rotating pinch gripper still needs an OY motor-to-joint calibration before real gripper control: the current driver maps a motor travel of `0` to `-1.0472` radians onto the old linear gripper range `0` to `0.044` meters, while the 2.0 model uses an approximately `0.7854`-radian revolute joint. Parameters named `gripper_direction` and `gripper_zero_offset` are not implemented in that driver. Changing the description alone cannot establish the new motor direction, zero, or travel. Until those values are measured and the OY driver and MoveIt gripper limits are updated, use the `v2/oy_bimanual_none` or `v2/oy_single_none` preset for arm-only control, or use the 2.0 pinch preset for visualization. The current OY bringup selects presets via `ee_type`; its `none` mode can select the arm-only model.

Use `arm_type:=v10` to select the compatible OpenArm 1.0 presets. The package version in `package.xml` is independent of the robot hardware version.

## Related links

- 📚 Read the [documentation](https://docs.openarm.dev/software/description)
- 💬 Join the community on [Discord](https://discord.gg/FsZaZ4z3We)
- 📬 Contact us through <openarm@enactic.ai>

## License

[Apache License 2.0](LICENSE.txt)

Copyright 2025 Enactic, Inc.

## Code of Conduct

All participation in the OpenArm project is governed by our
[Code of Conduct](CODE_OF_CONDUCT.md).
