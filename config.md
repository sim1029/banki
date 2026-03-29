# Banki Configuration

## milestones
List of card-count milestones that trigger a cat popup during a review session.
Each milestone fires exactly once per session.

Default: `[10, 25, 50, 100, 200]`

## due_card_threshold
Show a popup when Anki loads your profile and total due cards exceeds this number.
Set to `0` to disable.

Default: `100`

## display_duration_ms
How long (in milliseconds) each popup stays on screen before auto-dismissing.
Click the popup to dismiss it early.

Default: `4000` (4 seconds)

## session_end_popup
Whether to show a popup when you finish a review session (leave the reviewer).

Default: `true`

## leech_popup
Whether to show a popup when a card becomes a leech.

Default: `true`

## sounds_enabled
Whether to play sound effects alongside popups. Drop `.mp3` files into `resources/sounds/`
following the naming convention in `resources/sounds/README.md`.

Default: `true`
