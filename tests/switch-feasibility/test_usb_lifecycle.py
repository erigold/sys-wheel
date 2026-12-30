import unittest
from unittest.mock import Mock

from usb_lifecycle import State, Trial


class Lifecycle(unittest.TestCase):
    def setUp(self):
        self.io = Mock(spec_set="acquire open_in post_in wait_ms clear_event reports copy_in retired close_endpoint close_interface release_page".split())
        self.io.acquire.return_value = self.io.open_in.return_value = True
        self.io.close_endpoint.return_value = self.io.close_interface.return_value = True
        self.io.post_in.return_value = 0
        self.io.wait_ms.return_value = "signaled"
        self.io.reports.return_value = [(0, 7, 64, 0, 64)]
        self.io.copy_in.side_effect = bytes
        self.t = Trial(self.io)

    def start(self):
        self.t.acquire()
        self.t.open()
        self.t.submit(7)

    def blocked(self):
        self.assertTrue(self.t.pending)
        with self.assertRaises(RuntimeError):
            self.t.close()
        with self.assertRaises(RuntimeError):
            self.t.submit(8)
        self.io.release_page.assert_not_called()
        self.io.close_endpoint.assert_not_called()
        self.io.copy_in.assert_not_called()

    def test_success(self):
        self.start()
        self.t.wait()
        self.assertEqual(self.t.state, State.TRANSFER_COMPLETED)
        self.assertEqual(self.t.data, bytes(64))
        self.io.open_in.assert_called_once_with(0x81, 1, 64)
        self.io.wait_ms.assert_called_once_with(250)
        self.t.close()
        self.assertEqual(self.t.state, State.CLOSED)
        with self.assertRaises(RuntimeError):
            self.t.close()
        self.io.release_page.assert_called_once()

    def test_pending_reuse(self):
        self.start()
        self.blocked()
        self.io.post_in.assert_called_once()

    def test_deadlines(self):
        self.start()
        self.io.wait_ms.return_value = "timeout"
        self.t.wait()
        self.blocked()
        self.t.wait()
        self.blocked()
        with self.assertRaises(RuntimeError):
            self.t.wait()
        self.assertEqual(self.io.wait_ms.call_count, 2)

    def test_disconnect_then_late_completion(self):
        self.start()
        self.io.wait_ms.side_effect = ["removed", "signaled"]
        self.t.wait()
        self.assertEqual(self.t.state, State.DEVICE_DISCONNECTED)
        self.blocked()
        self.t.wait()
        self.assertFalse(self.t.pending)
        self.io.copy_in.assert_not_called()
        self.t.close()

    def test_disconnect_invalidates_copy(self):
        self.start()
        self.t.wait()
        self.t.disconnect()
        self.assertIsNone(self.t.data)

    def test_open_failure(self):
        self.io.open_in.return_value = False
        self.t.acquire()
        self.t.open()
        with self.assertRaises(RuntimeError):
            self.t.submit(7)
        self.t.close()
        self.io.close_endpoint.assert_not_called()
        self.io.close_interface.assert_called_once()

    def test_unknown_submission(self):
        self.io.post_in.return_value = None
        self.start()
        self.blocked()
        with self.assertRaises(RuntimeError):
            self.t.wait()

    def test_bad_reports(self):
        valid = (0, 7, 64, 0, 64)
        for reports in (None, [], [valid[:4]], [valid, valid], [(0, 7, 64, 1, 0)],
                        [(1, 7, 64, 0, 64)], [(0, 8, 64, 0, 64)],
                        [(0, 7, 65, 0, 64)], [(0, 7, 64, 0, 65)]):
            with self.subTest(reports=reports):
                self.t = Trial(self.io)
                self.start()
                self.io.reports.return_value = reports
                self.t.wait()
                self.assertEqual(self.t.state, State.TRANSFER_ERROR)
                self.blocked()

    def test_short_completion(self):
        self.start()
        self.io.reports.return_value = [(0, 7, 64, 0, 5)]
        self.t.wait()
        self.assertEqual(self.t.data, bytes(5))

    def test_timeout_then_late(self):
        self.start()
        self.io.wait_ms.side_effect = ["timeout", "signaled"]
        self.t.wait()
        self.t.wait()
        self.io.copy_in.assert_not_called()
        self.t.close()

    def test_failed_endpoint_close(self):
        self.start()
        self.t.wait()
        self.io.close_endpoint.return_value = None
        self.t.close()
        self.assertEqual(self.t.state, State.CLEANUP)
        self.io.close_interface.assert_not_called()
        self.io.release_page.assert_not_called()
        with self.assertRaises(RuntimeError):
            self.t.submit(9)
        with self.assertRaises(RuntimeError):
            self.t.close()

    def test_partial_cleanup(self):
        self.start()
        self.t.wait()
        self.io.close_interface.return_value = False
        self.t.close()
        self.assertFalse(self.t.endpoint)
        self.assertTrue(self.t.interface)
        self.assertEqual(self.t.state, State.CLEANUP)
        self.io.release_page.assert_not_called()

    def test_report_ipc_failure(self):
        self.start()
        self.io.reports.side_effect = OSError("receive")
        with self.assertRaises(OSError):
            self.t.wait()
        self.blocked()

    def test_empty_completion_not_empty_report(self):
        self.start()
        self.io.reports.return_value = [(0, 7, 64, 0, 0)]
        self.t.wait()
        self.assertFalse(self.t.pending)
        self.assertEqual(self.t.state, State.TRANSFER_ERROR)
        self.io.copy_in.assert_not_called()
        self.t.close()

    def test_out_of_order(self):
        for action in (self.t.open, self.t.wait, lambda: self.t.submit(1)):
            with self.assertRaises(RuntimeError):
                action()
        self.io.acquire.return_value = False
        self.t.acquire()
        with self.assertRaises(RuntimeError):
            self.t.open()
        self.t.close()
        self.io.close_interface.assert_not_called()

    def test_caller_id_is_opaque(self):
        for token in (0, 10_000_000_000, (1 << 64) - 1):
            with self.subTest(token=token):
                t = Trial(self.io)
                t.acquire()
                t.open()
                t.submit(token)
                self.io.reports.return_value = [(0, token, 64, 0, 64)]
                t.wait()
                self.io.wait_ms.assert_called_with(250)
                self.assertEqual(t.state, State.TRANSFER_COMPLETED)
                t.close()

    def test_hypothetical_terminal_service_timeout(self):
        self.start()
        self.io.reports.return_value = [(0, 7, 64, "service-timeout", 0)]
        self.io.retired.return_value = True
        self.t.wait()
        self.io.retired.assert_called_once_with(0, 7)
        self.assertEqual(self.t.state, State.TRANSFER_ERROR)
        self.io.copy_in.assert_not_called()
        self.t.close()
        self.assertEqual(self.t.state, State.CLOSED)

    def test_timeout_status_without_retirement(self):
        self.start()
        self.io.reports.return_value = [(0, 7, 64, "service-timeout", 0)]
        self.io.retired.return_value = False
        self.t.wait()
        self.blocked()

    def test_unrelated_timeout_cannot_retire(self):
        self.start()
        self.io.reports.return_value = [(0, 8, 64, "service-timeout", 0)]
        self.io.retired.return_value = True
        self.t.wait()
        self.io.retired.assert_not_called()
        self.blocked()

    def test_owner_lost_while_pending(self):
        self.start()
        self.t.owner_lost()
        self.assertEqual(self.t.state, State.OWNER_LOST)
        self.blocked()
        with self.assertRaises(RuntimeError):
            self.t.wait()
        self.io.close_interface.assert_not_called()

    def test_owner_lost_during_partial_cleanup(self):
        self.start()
        self.t.wait()
        self.io.close_interface.side_effect = OSError("lost IPC reply")
        with self.assertRaises(OSError):
            self.t.close()
        self.t.owner_lost()
        self.assertIsNone(self.t.data)
        with self.assertRaises(RuntimeError):
            self.t.close()
        self.io.release_page.assert_not_called()
