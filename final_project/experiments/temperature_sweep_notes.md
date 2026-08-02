# Gemini Transport and Temperature Experiment Notes

## API diagnosis

The original Python SDK path was unreliable in this local environment. A tiny SDK request to `gemini-2.5-flash` hung inside Python TCP connection setup, and direct `httpx` / Python stdlib HTTPS showed the same behavior. The same request through the Gemini REST endpoint with system `curl` completed immediately, so the issue was not API credits, model access, or the API key.

The benchmark runner now supports `--gemini-transport curl`, which uses the REST API through `curl` and avoids the local Python HTTPS transport problem.

## Configuration used for the new runs

- Model: `gemini-2.5-flash`
- Transport: Gemini REST API through `curl`
- Structured output: JSON schema
- Thinking budget: `0`
- Temperatures tested on the 50-example sample: `0`, `0.2`, `0.7`
- Larger validation run: 100 examples at temperature `0`
- Safety setting: `--relaxed-safety-settings` for the synthetic benchmark text

## Main finding

Temperature did not materially improve exact-span performance on the 50-example sample. Temperature `0` was the most defensible default because it produced the highest or nearly highest F1 while being easiest to justify as a reproducible extraction setting.

The larger 100-example run confirmed the same overall pattern: Gemini substantially outperformed Presidio on recall and F1, while Presidio remained faster and fully local.

## Remaining Gemini limitation

One synthetic benchmark row still returned `PROHIBITED_CONTENT` even with configurable safety thresholds set to `BLOCK_NONE`. This should be reported as an invalid-output / safety-filter case, not a quota or timeout failure.
