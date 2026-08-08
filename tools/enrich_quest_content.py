"""One-time development tool for enriching checked-in quest narratives."""

from pathlib import Path
import re
import textwrap


ROOT = Path(__file__).resolve().parents[1]
STAGES = ROOT / "stages"
ENCOUNTERS = ROOT / "encounters"

ENVIRONMENT_OPENINGS = (
    "Wind combs the meadow grass into long green waves as the road narrows ahead.",
    "Ancient branches knit a shifting roof above the forest trail.",
    "Clear water chatters over pale stones beside the winding path.",
    "Snow hisses across the high mountain pass beneath a hard gray sky.",
    "Mineral light glimmers along the cavern walls as echoes multiply in the dark.",
    "Waterfall mist drifts across the river trail and beads on your armor.",
    "The dark forest closes behind you, swallowing every familiar landmark.",
    "Heat shimmers above the badlands while dust curls around your boots.",
    "Sun-baked crags rise like broken battlements along the exposed ridge.",
    "Cold spray crosses the broad lakeshore as deep water rolls against black stones.",
)

PROGRESSION_BEATS = (
    "Far beyond the horizon, the Evil Wizard's tower is only a bruise against the sky.",
    "A weathered milestone bears the wizard's sigil, confirming that you have entered his domain.",
    "Fresh tracks cross your route and vanish toward cover before you can identify them.",
    "The road forks around a newly ruined shrine whose candles still smoke.",
    "A distant bell sounds once, although no village appears on any map.",
    "The air grows unnaturally still, and even your footsteps seem reluctant to follow.",
    "Black birds wheel toward the tower, carrying scraps of silver ribbon in their claws.",
    "Magic prickles across your skin as crooked spires become visible through the haze.",
    "The final wild country falls behind you, leaving only the tower road ahead.",
    "The tower fills the horizon now; its gate stands open as though your arrival was expected.",
)

ENCOUNTER_FALLOUT = (
    "A low note hums through the ground while you weigh the offer.",
    "Something unseen circles once beyond the edge of your vision.",
    "The stranger keeps one hand hidden and watches your expression carefully.",
    "A gust scatters dust across the scene, briefly revealing a second set of tracks.",
    "The wizard's mark flashes on a nearby stone and then fades.",
    "For one breath, the surrounding wilderness becomes completely silent.",
    "A distant raven calls twice, as if impatient for your answer.",
    "The path behind you seems subtly different when you glance back.",
    "Cold blue sparks drift through the air and vanish before touching the earth.",
    "Whatever you decide, you sense that the tower has taken notice.",
)


def replace_narrative(path, narrative):
    text = path.read_text(encoding="utf-8")
    wrapped = textwrap.fill(narrative, width=72)
    updated, count = re.subn(
        r"(?ms)(^NARRATIVE:\n).*?(?=\n\n(?:CHOICES:|OPTION1:))",
        lambda match: match.group(1) + wrapped,
        text,
        count=1,
    )
    if count != 1:
        raise ValueError(f"Could not replace narrative in {path.name}")
    path.write_text(updated, encoding="utf-8")


def current_narrative(path):
    text = path.read_text(encoding="utf-8")
    match = re.search(
        r"(?ms)^NARRATIVE:\n(.*?)(?=\n\n(?:CHOICES:|OPTION1:))",
        text,
    )
    if not match:
        raise ValueError(f"Could not read narrative in {path.name}")
    return " ".join(line.strip() for line in match.group(1).splitlines())


def main():
    for location in range(10):
        for stage in range(10):
            path = STAGES / f"stage_{stage:02d}_L{location}.txt"
            replace_narrative(
                path,
                f"{ENVIRONMENT_OPENINGS[location]} {PROGRESSION_BEATS[stage]}",
            )

    for location in range(10):
        for encounter in range(10):
            path = ENCOUNTERS / f"EC{location}{encounter}.txt"
            original = current_narrative(path)
            for fallout in ENCOUNTER_FALLOUT:
                if original.endswith(f" {fallout}"):
                    original = original[: -len(fallout) - 1]
                    break
            replace_narrative(
                path,
                f"{original} {ENCOUNTER_FALLOUT[encounter]}",
            )


if __name__ == "__main__":
    main()
