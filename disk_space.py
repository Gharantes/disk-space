#!/usr/bin/python3
"""Window showing used and free space on each real disk."""
import re
import shutil


def real_mounts(mounts_text):
    """Mount points of block devices from /proc/mounts text, one per device, skipping snap images."""
    seen, result = set(), []
    for line in mounts_text.splitlines():
        device, mountpoint, fstype = line.split()[:3]
        if device.startswith("/dev/") and fstype != "squashfs" and device not in seen:
            seen.add(device)
            # /proc/mounts writes spaces and other special chars as octal escapes (\040)
            result.append(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), mountpoint))
    return result


def format_size(n):
    """Bytes as a short human string in powers of 1024, like df -h."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.0f} {unit}" if unit in ("B", "KB") or n >= 100 else f"{n:.1f} {unit}"
        n /= 1024


def main():
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import GLib, Gtk

    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, border_width=16)
    with open("/proc/mounts") as f:
        mounts = real_mounts(f.read())
    for mount in mounts:
        try:
            usage = shutil.disk_usage(mount)
        except OSError:
            continue
        # used / (used + free) is the percentage df reports
        capacity = usage.used + usage.free
        fraction = usage.used / capacity if capacity else 0

        label = Gtk.Label(xalign=0)
        label.set_markup(
            f"<b>{GLib.markup_escape_text(mount)}</b>   "
            f"{format_size(usage.free)} free of {format_size(usage.total)}"
        )
        bar = Gtk.ProgressBar(fraction=fraction, text=f"{fraction:.0%} used", show_text=True)
        box.pack_start(label, False, False, 0)
        box.pack_start(bar, False, False, 0)
        box.pack_start(Gtk.Box(height_request=8), False, False, 0)

    win = Gtk.Window(title="Disk space", default_width=420)
    win.add(box)
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
