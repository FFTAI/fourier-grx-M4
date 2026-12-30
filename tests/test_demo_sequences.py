import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from tests import OFFLINE_CONFIG, ROOT


UDP_DEMO_DIR = ROOT / "demo" / "udp"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeUdpClient:
    instances = []

    def __init__(self, host=None):
        self.host = host
        self.server_addr = ("127.0.0.1", 5566)
        self.events = []
        self.sleeps = []
        self.receive = Mock(side_effect=[None, ("task", {"robot_task_state": 4129, "flag_task_finish": 1})])
        self.closed = False
        self.__class__.instances.append(self)

    def send_task_command(self, task_id):
        self.events.append(("task", int(task_id)))

    def publish(self, key, value):
        self.events.append(("publish", key, dict(value)))

    def close(self):
        self.closed = True


class FakeHeartbeat:
    def __init__(self, client):
        self.client = client

    def stop(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False


class UdpDemoSequenceTest(unittest.TestCase):
    def load_demo(self, filename, module_name):
        if str(UDP_DEMO_DIR) not in sys.path:
            sys.path.insert(0, str(UDP_DEMO_DIR))
        return load_module(module_name, UDP_DEMO_DIR / filename)

    def run_demo(self, filename, module_name):
        FakeUdpClient.instances.clear()
        module = self.load_demo(filename, module_name)
        sleeps = []

        with patch.object(module, "FourierUdpClient", FakeUdpClient), \
                patch.object(module, "HeartbeatSender", FakeHeartbeat), \
                patch.object(module.time, "sleep", side_effect=sleeps.append):
            function_name = "demo_virtual_panel" if "virtual_panel" in filename else "demo_walk"
            getattr(module, function_name)(host="127.0.0.1")

        self.assertEqual(len(FakeUdpClient.instances), 1)
        client = FakeUdpClient.instances[0]
        return module, client, sleeps

    def assert_common_sequence(self, client):
        self.assertEqual(client.events[:5], [("task", 1)] * 5)
        self.assertEqual(
            client.events[5:10],
            [
                (
                    "publish",
                    "grx",
                    {
                        "virtual_panel_command_start": False,
                        "virtual_panel_command_stop": False,
                        "virtual_panel_command_pause": False,
                    },
                )
            ] * 5,
        )
        start_event = client.events[11]
        self.assertEqual(start_event[0:2], ("publish", "grx"))
        self.assertTrue(start_event[2]["virtual_panel_command_start"])
        self.assertFalse(start_event[2]["virtual_panel_command_stop"])
        self.assertFalse(start_event[2]["virtual_panel_command_pause"])

    def test_virtual_panel_demo_orders_idle_clear_start_stop(self):
        module, client, sleeps = self.run_demo(
            "demo_virtual_panel.py",
            "m4_demo_udp_virtual_panel",
        )

        self.assert_common_sequence(client)
        self.assertEqual(client.events[10], ("task", module.TASK_WALK))
        self.assertEqual(
            client.events[12],
            (
                "publish",
                "grx",
                {
                    "virtual_panel_command_start": False,
                    "virtual_panel_command_stop": True,
                },
            ),
        )
        self.assertTrue(client.closed)
        self.assertEqual(sleeps[:5], [0.02] * 5)
        self.assertEqual(sleeps[5], 0.2)
        self.assertEqual(sleeps[6:11], [0.02] * 5)
        self.assertEqual(sleeps[11], 0.1)

    def test_walk_demo_orders_idle_clear_start_stop(self):
        module, client, sleeps = self.run_demo(
            "demo_walk.py",
            "m4_demo_udp_walk",
        )

        self.assert_common_sequence(client)
        self.assertEqual(
            client.events[10],
            ("task", module.TASK_ROTARY_JOINT_FORWARD_WALK),
        )
        self.assertEqual(
            client.events[12],
            (
                "publish",
                "grx",
                {
                    "virtual_panel_command_start": False,
                    "virtual_panel_command_stop": True,
                },
            ),
        )
        self.assertTrue(client.closed)
        self.assertEqual(sleeps[:5], [0.02] * 5)
        self.assertEqual(sleeps[5], 0.2)
        self.assertEqual(sleeps[6:11], [0.02] * 5)
        self.assertEqual(sleeps[11], 0.1)


    def test_walk_stop_retries_and_filters_feedback(self):
        module = self.load_demo("demo_walk.py", "walk_retry")
        client = FakeUdpClient()
        client.publish = Mock(side_effect=[OSError(), None, None, None, None])
        finished = ("task", {"robot_task_state": 4129, "flag_task_finish": 1})
        client.receive.side_effect = [
            finished, None, ("robot", finished[1]),
            ("task", {"robot_task_state": 1, "flag_task_finish": 1}),
            ("task", {"robot_task_state": 4129, "flag_task_finish": 0}),
            finished,
        ]
        heartbeat = Mock()
        with patch.object(module.time, "sleep"):
            module.stop_walk(client, heartbeat)
        heartbeat.stop.assert_called_once()
        self.assertEqual(client.receive.call_count, 6)
        self.assertEqual(client.publish.call_count, 5)
        for call in client.publish.call_args_list:
            self.assertEqual(call.args, ("grx", {
                "virtual_panel_command_start": False, "virtual_panel_command_stop": True,
            }))

    def test_walk_stop_summarizes_send_failures_once(self):
        module = self.load_demo("demo_walk.py", "walk_send_failure")
        client = FakeUdpClient()
        client.publish = Mock(side_effect=OSError("offline"))
        with patch.object(module.time, "sleep"), patch("builtins.print") as output:
            with self.assertRaisesRegex(RuntimeError, "未确认"):
                module.stop_walk(client, Mock())
        self.assertEqual(client.publish.call_count, 5)
        output.assert_called_once()
        self.assertIn("5/5", output.call_args.args[0])

    def test_walk_stop_timeout_closes_client(self):
        module = self.load_demo("demo_walk.py", "walk_timeout")
        client = FakeUdpClient()
        client.receive.side_effect = [None, None]
        with patch.object(module, "FourierUdpClient", return_value=client), \
                patch.object(module, "HeartbeatSender", FakeHeartbeat), \
                patch.object(module.time, "sleep"), \
                patch.object(module.time, "monotonic", side_effect=[0, 1, 2, 4]):
            with self.assertRaisesRegex(RuntimeError, "未确认"):
                module.demo_walk()
        self.assertTrue(client.closed)


class FakeSyncClient:
    instances = []

    def __init__(self):
        self.server_host = "127.0.0.1"
        self.server_port = 5566
        self.events = []
        self.closed = False
        self.__class__.instances.append(self)

    def server_discovered(self):
        return True

    def publish(self, key=None, value=None):
        self.events.append((key, dict(value)))

    def close(self):
        self.closed = True


@unittest.skipUnless(
    OFFLINE_CONFIG.exists(),
    "fourier-grx offline config is required for the SDK demo test",
)
class SdkMoveJointExitTest(unittest.TestCase):
    def test_completed_demo_forces_process_exit(self):
        module = load_module(
            "m4_demo_move_joint_exit",
            ROOT / "demo" / "developer" / "demo_move_joint.py",
        )
        fake_control_system = type(
            "FakeControlSystem",
            (),
            {
                "developer_mode": lambda self, **kwargs: 0,
                "get_info": lambda self: {},
            },
        )()
        module.control_system = fake_control_system

        with patch.object(module, "schedule"), \
                patch.object(module, "run_loop"), \
                patch.object(module.time, "sleep"), \
                patch.object(module.os, "_exit", side_effect=SystemExit(0)) as forced_exit:
            with self.assertRaises(SystemExit):
                module.main()

        forced_exit.assert_called_once_with(0)


@unittest.skipUnless(
    OFFLINE_CONFIG.exists(),
    "fourier-grx offline config is required for the SDK demo test",
)
class SdkVirtualPanelDemoSequenceTest(unittest.TestCase):
    def test_sdk_demo_orders_idle_clear_start_stop(self):
        FakeSyncClient.instances.clear()
        module = load_module(
            "m4_demo_user_virtual_panel",
            ROOT / "demo" / "user" / "demo_virtual_panel.py",
        )
        sleeps = []

        with patch.object(module, "SyncClientSocket", FakeSyncClient), \
                patch.object(module.time, "sleep", side_effect=sleeps.append):
            module.demo_virtual_panel()

        self.assertEqual(len(FakeSyncClient.instances), 1)
        client = FakeSyncClient.instances[0]
        idle = int(module.fourier_grx.TaskCommand.TASK_IDLE)
        walk = int(module.fourier_grx.TaskCommand.TASK_WALK)

        task_events = [
            int(value["robot_task_command"])
            for key, value in client.events
            if key == "task"
        ]
        self.assertEqual(task_events, [idle] * 5 + [walk])

        grx_events = [value for key, value in client.events if key == "grx"]
        self.assertEqual(
            grx_events[:5],
            [
                {
                    "virtual_panel_command_start": False,
                    "virtual_panel_command_stop": False,
                    "virtual_panel_command_pause": False,
                }
            ] * 5,
        )
        self.assertTrue(grx_events[5]["virtual_panel_command_start"])
        self.assertFalse(grx_events[5]["virtual_panel_command_stop"])
        self.assertFalse(grx_events[5]["virtual_panel_command_pause"])
        self.assertEqual(
            grx_events[6],
            {
                "virtual_panel_command_start": False,
                "virtual_panel_command_stop": True,
            },
        )
        self.assertTrue(client.closed)


if __name__ == "__main__":
    unittest.main()
