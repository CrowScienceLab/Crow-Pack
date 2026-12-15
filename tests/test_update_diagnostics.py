"""Failed checks are unknown, not proof that the installed app is current."""
import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from src.bridge.core_bridge import CoreBridge


class UpdateDiagnosticsTests(unittest.TestCase):
    def test_public_three_part_alias_compares_equal_to_1_7(self):
        self.assertEqual(CoreBridge._version_tuple('v1.7'), CoreBridge._version_tuple('v1.7.0'))
        self.assertGreater(CoreBridge._version_tuple('v1.7.1'), CoreBridge._version_tuple('v1.7'))

    def test_store_route_does_not_start_github_download(self):
        bridge = CoreBridge()
        with patch.object(bridge, '_is_packaged', return_value=True), \
                patch('src.bridge.core_bridge.urllib.request.urlopen') as request:
            bridge.downloadAndInstallUpdate('v1.7.1')
        request.assert_not_called()
        self.assertIsNone(bridge._update_job)

    def test_rate_limit_has_actionable_reason(self):
        error = HTTPError(CoreBridge.LATEST_RELEASE_API, 403, 'Forbidden', {'X-RateLimit-Remaining': '0'}, None)
        with patch('src.bridge.core_bridge.urllib.request.urlopen', side_effect=error):
            result = json.loads(CoreBridge()._check_github())
        self.assertFalse(result['success'])
        self.assertEqual(result.get('error_code'), 'rate_limit')

    def test_invalid_api_payload_does_not_lose_async_result(self):
        with patch('src.bridge.core_bridge.urllib.request.urlopen', return_value=io.BytesIO(b'[]')):
            result = json.loads(CoreBridge()._check_github())
        self.assertFalse(result['success'])
        self.assertEqual(result.get('error_code'), 'invalid_response')

    def test_unknown_channel_blocks_both_providers(self):
        bridge = CoreBridge()
        results = []
        bridge.updateCheckFinished.connect(results.append)
        with (
            patch.object(bridge, "_is_packaged", return_value=None),
            patch.object(bridge, "_check_store") as store,
            patch.object(bridge, "_check_github") as github,
        ):
            bridge.checkForUpdatesAsync()
            bridge.downloadAndInstallUpdate("v1.9")
        self.assertEqual(json.loads(results[0])["error_code"], "channel_error")
        self.assertIsNone(bridge._update_job)
        store.assert_not_called()
        github.assert_not_called()

    def test_changed_digest_stops_before_download(self):
        bridge = CoreBridge()
        release = {"tag_name": "v1.9", "assets": [{
            "name": "CrowPack-v1.9-Setup-x64.exe",
            "browser_download_url": "https://github.com/CrowScienceLab/Crow-Pack/releases/download/v1.9/CrowPack-v1.9-Setup-x64.exe",
            "digest": "sha256:" + "a" * 64,
            "size": 10,
        }]}
        original = io.BytesIO(json.dumps(release).encode())
        release["assets"][0]["digest"] = "sha256:" + "b" * 64
        changed = io.BytesIO(json.dumps(release).encode())
        with (
            patch("src.bridge.core_bridge.urllib.request.urlopen", side_effect=[original, changed]) as request,
            patch("src.bridge.core_bridge.subprocess.Popen") as launch,
        ):
            self.assertTrue(json.loads(bridge._check_github())["update_available"])
            bridge.downloadAndInstallUpdate("v1.9")
            bridge._update_job.join(timeout=5)
        self.assertEqual(request.call_count, 2)
        launch.assert_not_called()
