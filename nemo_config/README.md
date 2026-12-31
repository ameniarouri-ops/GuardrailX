# Optional NVIDIA NeMo Guardrails configuration

This directory is a starter configuration for integrating GuardrailX with NVIDIA NeMo Guardrails. It is optional: the deterministic GuardrailX engine works without NeMo, an LLM, or API credentials.

1. Install the extra: pip install -e ".[nemo]".
2. Configure a model provider supported by your installed NeMo version and set credentials in your environment.
3. Review config.yml and guardrails.co before use.
4. Load this directory with guardrailx.nemo_adapter.load_nemo_rails("nemo_config").

The sample config uses an OpenAI-compatible model entry. Provider compatibility can change between NeMo releases; verify against the installed version's documentation. The core test suite does not claim to execute NeMo.
