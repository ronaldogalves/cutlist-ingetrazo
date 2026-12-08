# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ronaldo Alves and CutList contributors.
"""Reading a painted part through material roles (D-007), with the cases
from the M0 spike."""
from __future__ import annotations

import pytest

from cutlist.model.materials import Library, MaterialSpec, Role
from cutlist.model.parts import (
    Excluded,
    Flag,
    Kind,
    PartOverride,
    RawPart,
    board_uid,
    painted_coverings,
    read_part,
)
from tests.boxes import box


def lib(**roles):
    return Library({n: MaterialSpec(n, role=r) for n, r in roles.items()})


def raw(faces, name="Part"):
    return RawPart(uid="u1", name=name, faces=faces)


EDGE_SIDES = {"W+": "length1", "W-": "length2", "L-": "width1",
              "L+": "width2"}


def test_unpainted_setup_reads_the_board():
    p = read_part(raw(box(0.7, 0.4, 0.018, default="MDF Branco")), lib())
    assert p.core == "MDF Branco"
    assert p.size == pytest.approx((0.7, 0.4, 0.018))
    assert p.face1 is p.face2 is None
    assert p.edges == (None,) * 4
    assert not p.flags


def test_plywood_baguette_unassigned_edge_texture():
    # Model D: 2 main faces compensado, 4 edge faces the texture "*".
    faces = box(1.982, 0.015, 0.015, default="*",
                paint={"T+": "COMPENSADO", "T-": "COMPENSADO"})
    p = read_part(raw(faces), lib())
    assert p.core == "COMPENSADO"
    assert Flag.UNASSIGNED in p.flags and p.unassigned == {"*"}


def test_plywood_baguette_with_appearance_role_is_clean():
    faces = box(1.982, 0.015, 0.015, default="*",
                paint={"T+": "COMPENSADO", "T-": "COMPENSADO"})
    p = read_part(raw(faces), lib(**{"*": Role.APPEARANCE}))
    assert p.core == "COMPENSADO"
    assert p.edges == (None,) * 4 and not p.flags


def test_formica_on_one_face_is_face_1():
    faces = box(0.7, 0.4, 0.0196, default="MDF",
                paint={"T-": "Formica"})
    p = read_part(raw(faces), lib(Formica=Role.COVERING))
    assert p.core == "MDF"
    assert p.face1 == "Formica" and p.face2 is None
    assert p.face1_side == "T-"


def test_decorative_face_is_face_1_without_any_covering_role():
    faces = box(0.7, 0.4, 0.018, default="MDF Branco",
                paint={"T-": "MDF Freijo"})
    p = read_part(raw(faces), lib(**{"MDF Branco": Role.BOARD}))
    assert p.face1_side == "T-"


def test_bands_named_looking_at_face_1():
    paint = {"W+": "Fita", "L-": "Fita"}
    p = read_part(raw(box(0.7, 0.4, 0.018, paint=paint)),
                  lib(Fita=Role.EDGE_BAND))
    assert dict(zip(("length1", "length2", "width1", "width2"),
                    p.edges, strict=True)) == \
        {"length1": "Fita", "length2": None, "width1": "Fita",
         "width2": None}


def test_flipping_face_1_mirrors_the_ends():
    paint = {"W+": "Fita", "L-": "Fita"}
    p = read_part(raw(box(0.7, 0.4, 0.018, paint=paint)),
                  lib(Fita=Role.EDGE_BAND), PartOverride(flip_face1=True))
    assert p.face1_side == "T-"
    assert p.edges == ("Fita", None, None, "Fita")


def test_ignored_material_is_excluded():
    p = read_part(raw(box(0.5, 0.5, 0.004, default="Vidro")),
                  lib(Vidro=Role.IGNORE))
    assert p.excluded is Excluded.IGNORED_MATERIAL


def test_excluded_by_user():
    p = read_part(raw(box(0.5, 0.4, 0.018)), lib(),
                  PartOverride(exclude=True, note="from stock"))
    assert p.excluded is Excluded.BY_USER and p.note == "from stock"


def test_surface():
    p = read_part(raw(box(0.5, 0.4, 0.0, default="Decal")), lib())
    assert p.excluded is Excluded.SURFACE


def test_no_material():
    p = read_part(raw(box(0.5, 0.4, 0.018, default=None)), lib())
    assert p.core is None and Flag.NO_MATERIAL in p.flags


def test_covering_everywhere_uses_the_board_it_goes_on():
    library = Library({"Formica": MaterialSpec(
        "Formica", role=Role.COVERING, applied_over="MDF 18 cru")})
    p = read_part(raw(box(0.5, 0.4, 0.0196, default="Formica")), library)
    assert p.core == "MDF 18 cru"
    assert p.face1 == p.face2 == "Formica"


def test_a_cabinet_merged_into_one_group_is_flagged():
    faces = box(0.6, 0.5, 0.018) + box(0.6, 0.5, 0.018, at=(0, 0, 0.7))
    p = read_part(raw(faces), lib())
    assert Flag.SEVERAL_SOLIDS in p.flags


def test_names_are_tidied():
    # Regression (model D): "GAB MONT INT " and "GAB MONT INT" are one part.
    a = read_part(raw(box(0.7, 0.4, 0.018), name="GAB MONT INT "), lib())
    b = read_part(raw(box(0.7, 0.4, 0.018), name=" GAB  MONT INT"), lib())
    assert a.name == b.name == "GAB MONT INT"


def test_a_board_thinner_than_it_comes_is_flagged():
    # antrrax's model (IngeTrazo #199): a 14 mm part on a 15 mm board.
    boards = Library({"Madeirado": MaterialSpec("Madeirado",
                                                thicknesses=(0.015, 0.018))})
    thin = read_part(raw(box(0.757, 0.08, 0.014, default="Madeirado")),
                     boards)
    assert Flag.ODD_THICKNESS in thin.flags
    right = read_part(raw(box(0.757, 0.08, 0.0152, default="Madeirado")),
                      boards)
    assert Flag.ODD_THICKNESS not in right.flags
    # No thicknesses listed: nothing to check against, no guessing.
    assert not read_part(raw(box(0.757, 0.08, 0.014, default="MDF")),
                         lib()).flags


def test_a_covering_s_thickness_is_not_the_board_s():
    specs = Library({
        "MDF": MaterialSpec("MDF", thicknesses=(0.018,)),
        "Formica": MaterialSpec("Formica", role=Role.COVERING,
                                thickness=0.0008)})
    p = read_part(raw(box(0.7, 0.4, 0.0188, default="MDF",
                          paint={"T+": "Formica"})), specs)
    assert Flag.ODD_THICKNESS not in p.flags


def test_a_board_modelled_without_its_painted_laminate_is_not_odd():
    # Regression (Apê Theodora 03, 2026-12-07): an 18 mm plywood top with
    # 0.8 mm laminate painted on was flagged, as if it were 17.2 mm.
    specs = Library({
        "Plywood": MaterialSpec("Plywood", thicknesses=(0.015, 0.018)),
        "MD26": MaterialSpec("MD26", role=Role.COVERING, thickness=0.0008)})
    p = read_part(raw(box(1.7, 0.68, 0.018, default="Plywood",
                          paint={"T+": "MD26"})), specs)
    assert Flag.ODD_THICKNESS not in p.flags
    off = read_part(raw(box(1.7, 0.68, 0.010, default="Plywood",
                            paint={"T+": "MD26"})), specs)
    assert Flag.ODD_THICKNESS in off.flags


def test_a_board_painted_only_on_its_container_is_found():
    # Regression (Apê Theodora 03, 2026-12-08): doors laminated on both
    # faces and banded all round, Plywood painted on the component only —
    # no face showed the board, so they read "(no material)".
    specs = Library({
        "Plywood": MaterialSpec("Plywood"),
        "MD26": MaterialSpec("MD26", role=Role.COVERING),
        "Formica": MaterialSpec("Formica", role=Role.COVERING),
        "Fita": MaterialSpec("Fita", role=Role.EDGE_BAND)})
    faces = box(0.817, 0.416, 0.018, default="Fita",
                paint={"T+": "MD26", "T-": "Formica"})
    door = read_part(RawPart(uid="d", name="A_P", faces=faces,
                             paint="Plywood"), specs)
    assert door.core == "Plywood" and Flag.NO_MATERIAL not in door.flags
    assert {door.face1, door.face2} == {"MD26", "Formica"}
    assert door.edges == ("Fita",) * 4
    # A covering or band painted on the container is not a board.
    lam = read_part(RawPart(uid="d", name="A_P", faces=faces, paint="MD26"),
                    specs)
    assert lam.core is None and Flag.NO_MATERIAL in lam.flags


def test_laminate_painted_on_a_board_becomes_a_piece():
    # Regression (Apê Theodora 03, 2026-12-07): MD26 painted on AB_TAMPO's
    # top was named on the part but never counted or laid out (D-020).
    specs = Library({
        "Plywood": MaterialSpec("Plywood"),
        "MD26": MaterialSpec("MD26", role=Role.COVERING, thickness=0.0008,
                             oversize=0.01),
        "Fita": MaterialSpec("Fita", role=Role.EDGE_BAND)})
    board = read_part(raw(box(1.7, 0.68, 0.018, default="Plywood",
                              paint={"T+": "MD26", "T-": "MD26",
                                     "W+": "Fita"}), name="AB_TAMPO"),
                      specs)
    pieces = painted_coverings([board], specs)
    assert [p.uid for p in pieces] == ["u1/face1", "u1/face2"]
    p = pieces[0]
    assert (p.kind, p.core, p.name) == (Kind.COVERING, "MD26", "AB_TAMPO")
    assert (p.length, p.width) == pytest.approx((1.7, 0.68))
    assert p.thickness == 0.0008 and p.exact_thickness
    assert (p.extra_length, p.extra_width) == pytest.approx((0.02, 0.02))
    assert p.painted_on == "u1" and board_uid(p.uid) == "u1"
    # Bands are already counted on the edges; an excluded board buys none.
    excluded = read_part(raw(box(1.7, 0.68, 0.018, default="Plywood",
                                 paint={"T+": "MD26"})), specs,
                         PartOverride(exclude=True))
    assert painted_coverings([excluded], specs) == []
