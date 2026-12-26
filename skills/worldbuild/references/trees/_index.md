# Tree index

Read this file to decide which tree files to load. Don't open every tree file to check. A tree in the notes' `_worldbuild/trees/` overrides the one of the same name here.

## Entities

Things that get their own single note. Always load `_shared.md` alongside the entity tree.

- **Location** (`location.md`): settlements, wilderness and natural features, structures and landmarks, regions and territories.
- **Plane / Cosmological layer** (`plane.md`): whole planes and demiplanes; a place inside a plane is a Location with the plane as its parent.
- **Faction / Organization** (`faction.md`): guilds, governments, criminal orgs, military orders, religious bodies; also covers political systems, economies, ranks, titles, and laws.
- **Character** (`character.md`): an individual named person, including deities (Divine toggle).
- **Species / Race / Ancestry** (`species.md`): sapient and non-sapient.
- **Creature / Monster** (`creature.md`): a notable individual, or a creature type too minor for a Species entry.
- **Religion / Belief system** (`religion.md`): doctrine and cosmology, independent of institution; skip it when one religious Faction note covers the same ground.
- **Culture** (`culture.md`): naming conventions, social ideals, customs.
- **Magic system** (`magic-system.md`): source, access, cost, limits.
- **Spell / Technique** (`spell.md`): a named spell under a Magic system, once there are enough to link individually.
- **Technology / Tech system** (`tech-system.md`): borrow Magic system's cost and limit questions if the tech works like magic.
- **Language / Script** (`language.md`): a spoken or written language.
- **Artifact / Object** (`artifact.md`): a specific object.
- **Historical event / Era** (`event.md`): wars and other bounded events.
- **Vehicle / Ship / Mount** (`vehicle.md`): anything ridden or crewed.
- **Calendar / Timekeeping system** (`calendar.md`): how time is counted.
- **Holiday / Custom / Ritual** (`custom.md`): an observed practice.
- **Condition / Affliction** (`condition.md`): disease, curse, or other affliction.
- **Document / Text** (`document.md`): about what a text says; the physical object is an Artifact.
- **Material / Resource** (`material.md`): a substance or resource.
- **Profession / Occupation** (`profession.md`): a line of work.
- **Myth / Legend** (`myth.md`): an in-world story.

**Out of scope:** plot and scene tracking, TTRPG session or campaign logs, and freeform prose.

## Compilation

Documents synthesized across many entity notes. They have a shallow scope, audience, and format tree and don't use `_shared.md`. See SKILL.md Step 4.

- **Story bible** (`story-bible.md`): the world or one arc in one reference.
- **Glossary** (`glossary.md`): short definitions of named terms.
- **Timeline / Chronology** (`timeline.md`): dated events in order.
- **Pantheon** (`pantheon.md`): the divine Characters.
- **Bestiary** (`bestiary.md`): non-sapient Species and Creatures.
- **Relationship map** (`relationship-map.md`): ties between Characters.

## Meta

Documents that govern trees and notes rather than describe world content. They don't use `_shared.md`.

- **Genre & theme template** (`genre-theme.md`): genre-wide guidance from the notes or outside research.
- **Style / tone guide** (`style-guide.md`): a standing reference for how notes are written.
