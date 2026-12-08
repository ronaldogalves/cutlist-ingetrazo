# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ronaldo Alves and CutList contributors.
"""From a painted solid to a part of the cut list (D-006, D-007).

The host hands in a :class:`RawPart` — a name and the part's faces with
the material each is drawn with. :func:`read_part` measures it, finds the
core board, the coverings on its two faces and the bands on its four
edges, decides which face is face 1, and raises flags instead of
guessing silently.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

from .geometry import FaceIn, Measured, measure
from .materials import Library, Role
from .text import tidy

#: Thinner than this (metres) a part is a surface, not a board — the same
#: limit as IngeTrazo's ``core.parts.SURFACE_BELOW``.
SURFACE_BELOW = 0.0005

#: At most this thick (metres), a part painted with a covering or band is
#: a piece of that covering or band, not a board (D-019 §1): HPL is
#: 0.6–1.3 mm, the thickest PVC band 2 mm, the thinnest board 3 mm.
PIECE_UP_TO = 0.002

#: The four edges, named looking at face 1 (D-007 §2). See ``_EDGE_SIDES``.
EDGES = ("length1", "length2", "width1", "width2")

#: Which side each edge is, by which side face 1 is on. Looking at face 1
#: with the length running left to right: length1 is the far edge, length2
#: the near one, width1 the left end, width2 the right end. Seen from the
#: other face the part is mirrored, so the two ends swap.
_EDGE_SIDES = {
    "T+": ("W+", "W-", "L-", "L+"),
    "T-": ("W+", "W-", "L+", "L-"),
}


class Flag(StrEnum):
    NOT_RECTANGULAR = "not_rectangular"     # cut-outs, angles: bounding box used
    SEVERAL_SOLIDS = "several_solids"       # boards merged into one group?
    NO_MATERIAL = "no_material"             # no face says what board it is
    UNASSIGNED = "unassigned_material"      # a finish whose role is not set
    ODD_THICKNESS = "odd_thickness"         # not one of the board's thicknesses
    NARROW_BAND = "narrow_band"             # a band too narrow for the part
    DOUBLE_COVER = "double_cover"           # laminate both painted and drawn


class Kind(StrEnum):
    """What a part is cut from (D-019)."""

    BOARD = "board"                 # a board, with its coverings and bands
    COVERING = "covering"           # a piece of laminate or veneer
    BAND = "band"                   # a piece of edge band


class Excluded(StrEnum):
    BY_USER = "by_user"
    IGNORED_MATERIAL = "ignored_material"
    SURFACE = "surface"


@dataclass(frozen=True)
class RawPart:
    """One part as the host found it."""

    uid: str
    name: str
    faces: tuple[FaceIn, ...]
    tag: str | None = None
    is_component: bool = False
    #: The name is IngeTrazo's automatic one ("Group 12"), not the user's.
    auto_named: bool = False
    #: What the group or component is painted with (its own, else its
    #: nearest painted container's): the board when every face carries a
    #: laminate or band of its own and none shows it.
    paint: str | None = None


@dataclass(frozen=True)
class PartOverride:
    """What the user set on one part (stored in ``group.ext``)."""

    flip_face1: bool = False
    exclude: bool = False
    note: str = ""
    #: ``None`` = from the material; else "length", "width" or "none".
    grain: str | None = None
    can_rotate: bool | None = None
    #: Oversize (D-013 §4): cut this much longer / wider than finished, to
    #: be brought to size later. ``None`` = from the board. Metres, total.
    extra_length: float | None = None
    extra_width: float | None = None
    #: The part's own custom field values, as ``((name, value), …)``.
    fields: tuple[tuple[str, str], ...] = ()

    @property
    def field_values(self) -> dict[str, str]:
        return dict(self.fields)

    def with_fields(self, values: dict) -> PartOverride:
        """These field values (empty ones removed), sorted for equality."""
        from dataclasses import replace
        clean = sorted((str(k), str(v)) for k, v in values.items() if v)
        return replace(self, fields=tuple(clean))

    def to_dict(self) -> dict:
        """Only what differs from no override (what ``group.ext`` keeps)."""
        d: dict = {"schema": 1}
        if self.flip_face1:
            d["flip_face1"] = True
        if self.exclude:
            d["exclude"] = True
        if self.note:
            d["note"] = self.note
        if self.grain is not None:
            d["grain"] = self.grain
        if self.can_rotate is not None:
            d["can_rotate"] = self.can_rotate
        if self.extra_length is not None:
            d["extra_length"] = self.extra_length
        if self.extra_width is not None:
            d["extra_width"] = self.extra_width
        if self.fields:
            d["fields"] = dict(self.fields)
        return d

    @property
    def is_empty(self) -> bool:
        return self == PartOverride()

    @classmethod
    def from_dict(cls, d) -> PartOverride:
        if not isinstance(d, dict):
            return cls()
        grain = d.get("grain")
        rot = d.get("can_rotate")

        def extra(key):
            v = d.get(key)
            ok = isinstance(v, (int, float)) and not isinstance(v, bool)
            return float(v) if ok and v >= 0 else None
        return cls(flip_face1=bool(d.get("flip_face1", False)),
                   exclude=bool(d.get("exclude", False)),
                   note=str(d.get("note") or ""),
                   grain=grain if grain in GRAINS else None,
                   can_rotate=rot if isinstance(rot, bool) else None,
                   extra_length=extra("extra_length"),
                   extra_width=extra("extra_width"),
                   ).with_fields(d.get("fields")
                                 if isinstance(d.get("fields"), dict) else {})


#: Grain directions a part can be set to (``None`` = from its material).
GRAINS = ("length", "width", "none")


@dataclass(frozen=True)
class Part:
    uid: str
    name: str
    length: float
    width: float
    thickness: float
    core: str | None
    face1: str | None                   # covering on face 1, None = as the core
    face2: str | None
    edges: tuple[str | None, ...]       # bands, in the order of EDGES
    face1_side: str                     # "T+" or "T-" in the part's frame
    tag: str | None = None
    is_component: bool = False
    auto_named: bool = False
    flags: frozenset[Flag] = frozenset()
    #: Finishes found on the part whose material has no role yet.
    unassigned: frozenset[str] = frozenset()
    excluded: Excluded | None = None
    note: str = ""
    grain: str | None = None
    can_rotate: bool | None = None
    #: Oversize in force (the part's, else its board's): the saw cuts
    #: ``length + extra_length`` × ``width + extra_width`` (D-013 §4).
    extra_length: float = 0.0
    extra_width: float = 0.0
    kind: Kind = Kind.BOARD
    #: The thickness was typed on the material, not measured: it is shown
    #: and grouped as typed, never rounded to the size tolerance (0.6 and
    #: 0.8 mm laminate are different products).
    exact_thickness: bool = False
    #: A covering painted on a board's face, listed as a piece of its own
    #: (D-020): the uid of that board. ``None`` for a part of the model.
    painted_on: str | None = None
    measured: Measured | None = field(default=None, compare=False, repr=False)

    @property
    def size(self) -> tuple[float, float, float]:
        return (self.length, self.width, self.thickness)

    @property
    def banded_edges(self) -> tuple[bool, ...]:
        return tuple(e is not None for e in self.edges)

    def covered_sides(self) -> dict[str, str]:
        """``side → material`` for each face or edge with a covering or a
        band painted on it, sides in the part's own frame (``"T+"``…)."""
        out = {}
        face2_side = "T-" if self.face1_side == "T+" else "T+"
        for side, name in ((self.face1_side, self.face1),
                           (face2_side, self.face2),
                           *zip(_EDGE_SIDES[self.face1_side], self.edges,
                                strict=True)):
            if name:
                out[side] = name
        return out


def _dominant(bucket: dict, accept=lambda m: True):
    best, area = None, 0.0
    for material, a in bucket.items():
        if material is not None and accept(material) and a > area:
            best, area = material, a
    return best


def _merge(*buckets: dict) -> dict:
    out: dict = {}
    for b in buckets:
        for m, a in b.items():
            out[m] = out.get(m, 0.0) + a
    return out


def _find_core(m: Measured, lib: Library, paint: str | None = None
               ) -> str | None:
    """The board: the board-like material on the two faces, else anywhere
    on the part, else the part's own paint (a door laminated on both faces
    and banded all round shows its plywood nowhere — Apê Theodora 03,
    2026-12-08), else the board a covering says it goes on."""
    faces = _merge(m.sides.get("T+", {}), m.sides.get("T-", {}))
    core = _dominant(faces, lib.is_board_like)
    if core is None:
        core = _dominant(_merge(*m.sides.values()), lib.is_board_like)
    if core is None and lib.is_board_like(paint):
        core = paint
    if core is None:
        for material in _merge(*m.sides.values()):
            spec = lib.get(material)
            if spec is not None and spec.role is Role.COVERING \
                    and spec.applied_over:
                return spec.applied_over
    return core


#: How far a modelled board may be from a listed thickness and still match.
THICKNESS_SLACK = 0.0005


def _odd_thickness(thickness: float, core: str | None, faces, lib: Library
                   ) -> bool:
    """A part 14 mm thick on a board that only comes 15 mm thick is a
    modelling slip the supplier would cut as 15 (antrrax's model on
    IngeTrazo #199). Checked only when the board lists its thicknesses —
    never guessed from its name. Coverings on the faces count when their
    own thickness is set up: the board under them is what is listed."""
    spec = lib.get(core)
    if spec is None or not spec.thicknesses:
        return False
    # Some model the finished part (18.8 mm: board and laminate), others
    # the board alone with the laminate only painted on (18 mm, Ronaldo's
    # practice). Either matches.
    under = thickness
    for name in faces:
        cover = lib.get(name)
        if cover is not None:
            under -= cover.thickness
    return all(abs(x - t) > THICKNESS_SLACK
               for t in spec.thicknesses for x in (thickness, under))


def _narrow_band(thickness: float, edges, lib: Library) -> bool:
    """A band narrower than the part plus the room to finish it (D-017
    §2): a 22 mm band cannot go on a 22 mm board. Only bands with a width
    are checked."""
    for name in set(filter(None, edges)):
        spec = lib.get(name)
        if spec is not None and spec.width > 0 and \
                spec.width + 1e-6 < thickness + spec.margin:
            return True
    return False


def _deduction(edges, lib: Library) -> tuple[float, float]:
    """How much shorter and narrower the board is cut for its bands, where
    the band says so (D-017 §3): bands on the ends (width1/2) shorten the
    length, bands on the long edges (length1/2) narrow the width."""
    def thick(name):
        spec = lib.get(name)
        return spec.thickness if spec is not None and spec.deduct else 0.0
    l1, l2, w1, w2 = edges
    return thick(w1) + thick(w2), thick(l1) + thick(l2)


def _piece_material(m: Measured, lib: Library) -> str | None:
    """The covering or band a thin part is a piece of (D-019 §1): its main
    faces are painted with it. ``None``: not a piece."""
    if m.thickness > PIECE_UP_TO + THICKNESS_SLACK:
        return None
    main = _merge(m.sides.get("T+", {}), m.sides.get("T-", {}))
    name = _dominant(main) or _dominant(_merge(*m.sides.values()))
    if lib.role(name) in (Role.COVERING, Role.EDGE_BAND):
        return name
    return None


def _read_piece(raw: RawPart, m: Measured, name: str, lib: Library,
                over: PartOverride) -> Part:
    """A piece of laminate or band drawn on its own (D-019 §2–3)."""
    spec = lib.get(name)
    kind = Kind.COVERING if spec.role is Role.COVERING else Kind.BAND
    flags: set[Flag] = set()
    if not m.is_flat_rectangle:
        flags.add(Flag.NOT_RECTANGULAR)
    if m.solids > 1:
        flags.add(Flag.SEVERAL_SOLIDS)
    if kind is Kind.BAND and spec.width > 0 and \
            spec.width + 1e-6 < m.width + spec.margin:
        flags.add(Flag.NARROW_BAND)
    extra = 2 * spec.oversize if kind is Kind.COVERING else 0.0
    return Part(
        uid=raw.uid, name=tidy(raw.name), length=m.length, width=m.width,
        thickness=spec.thickness if spec.thickness > 0 else m.thickness,
        exact_thickness=spec.thickness > 0,
        core=name, face1=None, face2=None, edges=(None,) * 4,
        face1_side="T+", tag=raw.tag, is_component=raw.is_component,
        auto_named=raw.auto_named, flags=frozenset(flags),
        excluded=Excluded.BY_USER if over.exclude else None,
        note=tidy(over.note), grain=over.grain, can_rotate=over.can_rotate,
        extra_length=over.extra_length if over.extra_length is not None
        else extra,
        extra_width=over.extra_width if over.extra_width is not None
        else extra,
        kind=kind, measured=m)


#: Joins a board's uid to the face its painted covering is on (group uids
#: are hex, so the two never clash).
PAINTED_SEP = "/"


def board_uid(uid: str) -> str:
    """The model part behind a cut-list uid: a painted covering's board."""
    return uid.split(PAINTED_SEP, 1)[0]


def painted_coverings(parts: list[Part], lib: Library) -> list[Part]:
    """A piece for every covering painted on a board's face (D-020), so
    laminate painted on is bought and laid out like laminate drawn on its
    own. Nothing is built in the model: the piece is the board's length ×
    width, plus the covering's oversize on each side; its thickness is the
    covering's when set up."""
    out = []
    for p in parts:
        if p.kind is not Kind.BOARD or p.excluded is not None:
            continue
        for slot, name in (("face1", p.face1), ("face2", p.face2)):
            spec = lib.get(name)
            if spec is None or spec.role is not Role.COVERING:
                continue
            extra = 2 * spec.oversize
            out.append(Part(
                uid=f"{p.uid}{PAINTED_SEP}{slot}", name=p.name,
                length=p.length, width=p.width, thickness=spec.thickness,
                exact_thickness=spec.thickness > 0, core=name,
                face1=None, face2=None, edges=(None,) * 4, face1_side="T+",
                tag=p.tag, is_component=p.is_component,
                auto_named=p.auto_named, grain=p.grain,
                can_rotate=p.can_rotate, extra_length=extra,
                extra_width=extra, kind=Kind.COVERING, painted_on=p.uid))
    return out


def read_part(raw: RawPart, lib: Library,
              override: PartOverride | None = None) -> Part:
    over = override or PartOverride()
    m = measure(list(raw.faces))
    piece = _piece_material(m, lib)
    if piece is not None:
        return _read_piece(raw, m, piece, lib, over)
    core = _find_core(m, lib, raw.paint)
    unassigned: set[str] = set()

    def slot(side: str) -> str | None:
        """What covers ``side``: a covering or band, or None (as the core)."""
        dom = _dominant(m.sides.get(side, {}))
        if dom is None or dom == core:
            return None
        role = lib.role(dom)
        if role in (Role.COVERING, Role.EDGE_BAND):
            return dom
        if role in (Role.APPEARANCE, Role.IGNORE):
            return None
        unassigned.add(dom)             # a board or a material not set up
        return None

    covers = {s: slot(s) for s in ("T+", "T-", "W+", "W-", "L+", "L-")}

    # Face 1: the face with a covering; else the decorative one (painted
    # unlike the core); else T+. The user can flip it.
    def finish(side):
        return _dominant(m.sides.get(side, {}))
    up, down = covers["T+"], covers["T-"]
    if up and not down:
        face1_side = "T+"
    elif down and not up:
        face1_side = "T-"
    elif finish("T-") not in (None, core) and finish("T+") in (None, core):
        face1_side = "T-"
    else:
        face1_side = "T+"
    if over.flip_face1:
        face1_side = "T-" if face1_side == "T+" else "T+"
    face2_side = "T-" if face1_side == "T+" else "T+"
    edges = tuple(covers[s] for s in _EDGE_SIDES[face1_side])

    flags: set[Flag] = set()
    if not m.is_rectangular:
        flags.add(Flag.NOT_RECTANGULAR)
    if m.solids > 1:
        flags.add(Flag.SEVERAL_SOLIDS)
    if unassigned:
        flags.add(Flag.UNASSIGNED)
    if _odd_thickness(m.thickness, core, (covers["T+"], covers["T-"]), lib):
        flags.add(Flag.ODD_THICKNESS)
    if _narrow_band(m.thickness, edges, lib):
        flags.add(Flag.NARROW_BAND)

    excluded = None
    if over.exclude:
        excluded = Excluded.BY_USER
    elif m.thickness < SURFACE_BELOW:
        excluded = Excluded.SURFACE
    elif core is None and lib.role(
            _dominant(_merge(*m.sides.values()))) is Role.IGNORE:
        excluded = Excluded.IGNORED_MATERIAL
    elif core is not None and lib.role(core) is Role.IGNORE:
        excluded = Excluded.IGNORED_MATERIAL
    if core is None and excluded is None:
        flags.add(Flag.NO_MATERIAL)

    board = lib.get(core)
    extra_length = over.extra_length if over.extra_length is not None \
        else (board.extra_length if board is not None else 0.0)
    extra_width = over.extra_width if over.extra_width is not None \
        else (board.extra_width if board is not None else 0.0)
    less_length, less_width = _deduction(edges, lib)
    extra_length -= less_length
    extra_width -= less_width
    return Part(
        uid=raw.uid, name=tidy(raw.name), length=m.length, width=m.width,
        thickness=m.thickness, core=core,
        face1=covers[face1_side], face2=covers[face2_side], edges=edges,
        face1_side=face1_side, tag=raw.tag, is_component=raw.is_component,
        auto_named=raw.auto_named, flags=frozenset(flags),
        unassigned=frozenset(unassigned), excluded=excluded,
        note=tidy(over.note),
        grain=over.grain, can_rotate=over.can_rotate,
        extra_length=extra_length, extra_width=extra_width, measured=m)
