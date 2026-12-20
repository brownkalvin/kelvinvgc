import pytest

from src.belief.schema import InferenceQuery, PokemonSlot, TeamRecord, normalize_id


def _sample_six() -> tuple[PokemonSlot, ...]:
    return (
        PokemonSlot("Rillaboom", item="Assault Vest", ability="Grassy Surge", moves=("Fake Out", "Grassy Glide", "Wood Hammer", "U-turn")),
        PokemonSlot("Sneasler", item="Grassy Seed", ability="Unburden", moves=("Dire Claw", "Close Combat", "Acrobatics", "Protect")),
        PokemonSlot("Incineroar", item="Safety Goggles", ability="Intimidate", moves=("Fake Out", "Flare Blitz", "Parting Shot", "Knock Off")),
        PokemonSlot("Froslass", item="Froslassite", ability="Cursed Body", moves=("Blizzard", "Shadow Ball", "Icy Wind", "Protect")),
        PokemonSlot("Heatran", item="Leftovers", ability="Flash Fire", moves=("Heat Wave", "Earth Power", "Protect", "Substitute")),
        PokemonSlot("Archaludon", item="Power Herb", ability="Stamina", moves=("Electro Shot", "Draco Meteor", "Flash Cannon", "Protect")),
    )


def test_normalize_id() -> None:
    assert normalize_id("Indeedee-F") == "indeedeef"
    assert normalize_id("Grassy Seed") == "grassyseed"
    assert normalize_id("U-turn") == "uturn"


def test_slot_rejects_five_moves_and_duplicates() -> None:
    with pytest.raises(ValueError, match="<= 4 moves"):
        PokemonSlot("Sneasler", moves=("Dire Claw", "Close Combat", "Acrobatics", "Protect", "Throat Chop"))

    with pytest.raises(ValueError, match="duplicate moves"):
        PokemonSlot("Sneasler", moves=("Protect", "protect"))


def test_team_record_valid_ots_and_replay() -> None:
    ots = TeamRecord(record_id="ots_001", source="ots_paste", opp_team=_sample_six(), date="2026-12-15")
    assert ots.opp_team[0].item == "assaultvest"
    assert ots.brought_complete is False

    replay = TeamRecord(
        record_id="rep_001",
        source="bo1_replay",
        opp_team=_sample_six(),
        observed_order=("Rillaboom", "Sneasler", "Froslass", "Incineroar"),
        brought_complete=True,
    )
    assert replay.observed_order == ("rillaboom", "sneasler", "froslass", "incineroar")


def test_team_record_rejects_broken_invariants() -> None:
    six = _sample_six()

    # Wrong team size
    with pytest.raises(ValueError, match="exactly 6 slots"):
        TeamRecord(record_id="bad_len", source="ots_paste", opp_team=six[:5])

    # Early forfeit marked complete with only 3 seen mons
    with pytest.raises(ValueError, match="requires 4 species"):
        TeamRecord(
            record_id="bad_complete",
            source="bo1_replay",
            opp_team=six,
            observed_order=("Rillaboom", "Sneasler", "Froslass"),
            brought_complete=True,
        )

    # Static OTS paste cannot carry match bring order
    with pytest.raises(ValueError, match="Static OTS"):
        TeamRecord(
            record_id="bad_ots",
            source="ots_paste",
            opp_team=six,
            observed_order=("Rillaboom", "Sneasler"),
        )


def test_inference_query_normalizes_exclusions() -> None:
    six = tuple(PokemonSlot(s.species) for s in _sample_six())
    q = InferenceQuery(
        opp_team=six,
        excluded_items_per_slot=(frozenset(), frozenset(), frozenset(), frozenset(), frozenset(), frozenset({"Assault Vest"})),
        revealed_order=("Rillaboom", "Sneasler"),
    )
    assert "assaultvest" in q.excluded_items_per_slot[5]
    assert q.revealed_order == ("rillaboom", "sneasler")