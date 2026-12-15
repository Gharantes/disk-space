import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from disk_space import format_size, real_mounts

MOUNTS = """\
/dev/sda2 / ext4 rw,noatime 0 0
proc /proc proc rw 0 0
tmpfs /tmp tmpfs rw 0 0
/dev/sda1 /boot/efi vfat rw 0 0
/dev/loop0 /var/lib/snapd/snap/core/1 squashfs ro 0 0
/dev/sda2 /home/bind ext4 rw 0 0
/dev/sdb1 /run/media/me/My\\040Drive exfat rw 0 0
"""


class RealMountsTest(unittest.TestCase):
    def test_keeps_block_devices_once_and_decodes_escapes(self):
        self.assertEqual(
            real_mounts(MOUNTS),
            ["/", "/boot/efi", "/run/media/me/My Drive"],
        )


class FormatSizeTest(unittest.TestCase):
    def test_units(self):
        self.assertEqual(format_size(512), "512 B")
        self.assertEqual(format_size(300 * 1024**2), "300 MB")
        self.assertEqual(format_size(582 * 1024**3), "582 GB")
        self.assertEqual(format_size(int(1.8 * 1024**4)), "1.8 TB")


if __name__ == "__main__":
    unittest.main()
