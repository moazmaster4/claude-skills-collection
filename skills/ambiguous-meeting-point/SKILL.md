---
name: ambiguous-meeting-point
description: Verify an ambiguous meeting point — a bridge, square, station, or landmark whose name also exists in another city — before building any route to it. Determine the city from the trip context first, search the name together with that city, and if no registered place matches, say so plainly and give the nearest confirmed landmark and its distance instead of inventing a precise location. Use whenever a meeting place name could belong to more than one city.
---

# Ambiguous meeting point

## Purpose

Stop the classic failure: a local bridge or square shares its name with a
famous place in a big city, the assistant silently assumes the famous one,
and the whole route, departure time, and fare are built for the wrong city.

## Workflow

1. **Fix the city from context first.** Before searching anything, establish
   which city the trip is actually in: where the user starts, who they are
   meeting, what the appointment is, and which places were already named in
   the conversation. The meeting point inherits that city unless evidence
   says otherwise. Never default to the capital or the largest city with a
   place of that name.
2. **Search name + city together.** Look up the exact name paired with the
   context city (maps, local listings, local social groups). A bare-name
   search returns the famous place and proves nothing about the local one.
3. **Check whether a registered place exists.** Three outcomes, handled
   differently:
   - A place with that name is registered in the context city: use it, and
     name a nearby confirmed landmark so the user can recognize the spot.
   - No registered place, but a plausible local referent exists (a studio,
     shop, or building with that name near a known bridge or square): say
     plainly that no place is registered under that name, give the nearest
     confirmed landmark, its approximate distance and direction from the
     likely spot, and advise confirming by phone from that landmark.
   - Nothing matches at all: say so, and ask the person who named the point
     for a landmark, a street, or a shared location pin. Do not guess.
4. **Only then build the route.** Route, vehicle, fare, and departure time
   come after the spot is verified. A route to an unverified point is not a
   plan; it is a guess with formatting.
5. **State the confidence.** Tell the user which outcome applied — registered
   place, unregistered name with nearest landmark, or unknown — so they know
   how much to trust the pin.

## Limits

- Local names for bridges, squares, and stops are often unofficial; absence
  from a map does not mean the place does not exist, and presence in another
  city does not mean it exists in this one.
- Distances to the nearest landmark are estimates unless measured on a map;
  label them as approximate.
- Never present an invented precise location ("the bridge next to X street")
  when the search found nothing. An honest "not registered, nearest confirmed
  point is Y, about 200 metres away" beats a confident fabrication.

## Verification

- The city used for the search matches the trip context, and the reply names
  that city explicitly.
- The reply states which of the three outcomes applied.
- If a landmark and distance are given, both come from an actual search
  result, not from memory of a similarly named place elsewhere.
