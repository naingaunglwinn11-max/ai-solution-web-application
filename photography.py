"""Responsive derivatives of the specifically approved editorial photographs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Photo:
    name: str
    widths: tuple[int, ...]
    height: int
    alt: str

    @property
    def width(self):
        return self.widths[-1]

    @property
    def asset(self):
        return f"images/editorial/{self.name}-{self.width}.webp"


ATRIUM_WIDE = Photo("p03-wide", (1120, 1600, 2160, 2880), 1200,
                    "Curved glass roof and sweeping balcony of a monochrome atrium")
ATRIUM_COMPACT = Photo("p03-compact", (480, 800, 1200, 1600), 1067, ATRIUM_WIDE.alt)
OFFICE = Photo("a01", (400, 720, 1080), 1440, "Stacked glass walkways through a bright office interior")
WORKPLACE = Photo("a02", (480, 800, 1440), 810, "People working at desks in an open office, in black and white")

SERVICE_PHOTOS = {
    "automation": Photo("s01", (480, 800, 1280), 720, "People discussing coloured notes on a glass wall"),
    "assistant": Photo("s02", (320, 560, 800), 1200, "Hands using a laptop at a desk beside a window"),
    "prototype": Photo("s03", (480, 800, 1280), 960, "Hand-drawn website wireframe beside an orange pen"),
    "security": Photo("s04", (480, 800, 1280), 718, "Cables and equipment in illuminated server racks"),
    "analytics": Photo("s05", (480, 800, 1280), 921, "Analytics dashboard showing charts and performance measures"),
    "integration": Photo("s06", (480, 800, 1280), 967, "Blue Ethernet cables connected to network equipment"),
}
