# Copyright 2026 Enactic, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from pathlib import Path
from urllib.parse import urlparse

from support import ROOT, expand, packages
import yaml


def test_shipped_presets_expand_and_resolve_resources():
    robots = [('<shared>', '<default>', expand(
        entry='urdf/openarm.urdf.xacro', ros2_control=True,
        use_fake_hardware=True, emit_grasp_frame=True))]
    for group in ('v1', 'v2'):
        for path in sorted((ROOT/'presets'/group).glob('*.yaml')):
            robot = expand(entry='urdf/openarm.urdf.xacro',
                           robot_preset=f'{group}/{path.stem}', ros2_control=True,
                           use_fake_hardware=True, emit_grasp_frame=True)
            robots.append((group, path.stem, robot))
    for kind in ('arm', 'body', 'accessory', 'end_effector', 'sensor'):
        kind_root = ROOT/'assets'/kind
        if not kind_root.is_dir():
            continue
        for directory in sorted(kind_root.iterdir()):
            if directory.is_dir():
                component = f'{kind}/{directory.name}'
                preview = directory/'config'/'preview.yaml'
                settings = yaml.safe_load(preview.read_text()) or {} \
                    if preview.is_file() else {}
                robots.append(('component', component, expand(
                    entry='urdf/component.urdf.xacro', component=component,
                    config=repr(settings.get('config')))))
    assert robots, 'No presets or components were expanded'
    for version, name, robot in robots:
        for mesh in robot.findall('.//geometry/mesh'):
            uri = urlparse(mesh.get('filename'))
            if uri.scheme == 'package':
                share = ROOT if uri.netloc == 'openarm_description' else Path(
                    packages.get_package_share_directory(uri.netloc))
                assert (share/uri.path.lstrip('/')
                        ).is_file(), (version, name, mesh.attrib)
            elif uri.scheme in ('', 'file'):
                assert Path(uri.path).is_file(), (version, name, mesh.attrib)


def test_oy_presets_and_ros2_control_contracts():
    cases = [
        ('v2/oy_bimanual', 2, 8, 'pinch_gripper', 'gripper'),
        ('v2/oy_bimanual_rohand', 2, 13, 'rohand', 'dex_hand'),
        ('v2/oy_bimanual_none', 2, 7, '', 'none'),
        ('v2/oy_single', 1, 8, 'pinch_gripper', 'gripper'),
        ('v2/oy_single_rohand', 1, 13, 'rohand', 'dex_hand'),
        ('v2/oy_single_none', 1, 7, '', 'none'),
    ]
    for preset, num_systems, num_joints, expected_ee, expected_hand in cases:
        robot = expand(
            entry='urdf/oy_openarm.urdf.xacro',
            robot_preset=preset,
            use_fake_hardware=True,
            emit_grasp_frame=True,
        )
        assert robot.get('name') == 'openarm_v20'
        systems = robot.findall('ros2_control')
        assert len(systems) == num_systems, (preset, len(systems))
        for system in systems:
            plugin = system.find('hardware/plugin').text.strip()
            assert plugin == 'openarm_hardware/OpenArm_oyHW', (preset, plugin)
            params = {
                p.get('name'): (p.text or '').strip()
                for p in system.findall('hardware/param')
            }
            assert params.get('ee_type') == expected_ee, (preset, params)
            assert params.get('hand_type') == expected_hand, (preset, params)
            assert 'kp1' not in params and 'arm_type' not in params
            joints = system.findall('joint')
            assert len(joints) == num_joints, (preset, len(joints))
            arm_cifs = [c.get('name') for c in joints[0].findall('command_interface')]
            assert 'kp' in arm_cifs and 'kd' in arm_cifs, (preset, arm_cifs)
            if expected_hand == 'dex_hand':
                hand_joints = [j for j in joints if 'hand_joint' in j.get('name')]
                assert len(hand_joints) == 6
                for hj in hand_joints:
                    assert [c.get('name') for c in hj.findall('command_interface')] == ['position']


def test_oy_v20_bringup_entry_preserves_existing_driver_contract():
    for bimanual, ee_type, expected_systems, expected_hand in (
        ('true', 'openarm_hand', 2, 'gripper'),
        ('false', 'openarm_hand', 1, 'gripper'),
        ('true', 'none', 2, 'none'),
    ):
        robot = expand(entry='urdf/robot/oy_v20.urdf.xacro',
                       bimanual=bimanual, ee_type=ee_type,
                       use_fake_hardware=True)
        systems = robot.findall('ros2_control')
        assert len(systems) == expected_systems
        for system in systems:
            assert system.find('hardware/plugin').text.strip() == \
                'openarm_hardware/OpenArm_oyHW'
            params = {p.get('name'): (p.text or '').strip()
                      for p in system.findall('hardware/param')}
            assert params['hand_type'] == expected_hand
            assert 'gripper_direction' not in params
            assert 'gripper_zero_offset' not in params
            joints = [joint.get('name') for joint in system.findall('joint')]
            assert len(joints) == (8 if expected_hand == 'gripper' else 7)
            expected_last_joint = 'finger_joint1' if expected_hand == 'gripper' \
                else 'joint7'
            assert joints[-1].endswith(expected_last_joint)
