# Free Model Radar

Free Model Radar creates a timestamped, local snapshot of OpenRouter model variants whose IDs explicitly end in `:free` and whose public catalog lists zero input and output token prices. It keeps source URLs and verification time with every record, and flags stale snapshots rather than presenting yesterday's data as current.

## Scope

The first release reads OpenRouter's public model catalog only. It does not search every AI provider, inspect account-specific quotas, or determine whether an account is eligible for a model. It does not equate context-window size with a free token allowance. Free variants remain subject to changing provider and account limits.

## Install

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install .
```

## Quick start

```bash
free-model-radar refresh --output catalog.json
free-model-radar list --input catalog.json
free-model-radar status --input catalog.json --max-age-hours 24
```

`refresh` performs a public GET against `https://openrouter.ai/api/v1/models`. It does not require an API key. The snapshot is local and no telemetry is sent by this tool. Network errors fail without replacing the existing file.

## Data interpretation

The catalog parser uses a conservative inclusion rule: ID suffix `:free` plus `pricing.prompt == 0` and `pricing.completion == 0`. It records the model context length as context capacity only. Rate limits are linked to provider documentation, not copied into an assumed universal quota. The timestamp describes when this client fetched its catalog snapshot.

## Compatibility

| Target | Status |
|---|---|
| Python CLI | Implemented; parser tests use fixture data |
| OpenRouter catalog API | Endpoint URL configured; live fetch not executed in this environment |
| Other model providers | Not implemented |
| Agent platforms | No native integration tested |

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Tests use fixed fixture data and do not contact OpenRouter. Live availability requires `refresh` on the user's machine.

## Limitations

- A catalog row is not a guarantee of service uptime, quota, region availability, or account eligibility.
- This MVP doesn't capture per-account remaining quota or full pricing history.
- OpenRouter model metadata can change between snapshots.
- The parser intentionally misses free offers not marked with a `:free` model ID.

## Sources

- [OpenRouter public model catalog API](https://openrouter.ai/api/v1/models)
- [OpenRouter rate-limit documentation](https://openrouter.ai/docs/limits)

## License

MIT. See [LICENSE](LICENSE).
