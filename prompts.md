# prompts.md: single source for the Part 3 prompts

Slides 62, 63, 65, 66, 67, 70 use these exact texts. `tools/run_one.sh --prompt <id>` reads the first fenced block under `### <id>`. Never retype a prompt on a slide; copy it from here. Path spelling is `src/server.py` everywhere (slide 65 said `server.py`; fix it there in W5).

## Task prompt (S-A demo on 62, S-B runs on 63 and 70)

### endpoint

```text
Add an endpoint GET /bookings/{id} that returns one booking.
```

## Trigger set (slides 65, 66, 67). Run each 3 times per description.

### obvious

```text
Add an endpoint for a user's bookings.
```

### indirect

```text
Let clients fetch one booking by id.
```

### near-miss

```text
Explain what src/server.py does.
```
