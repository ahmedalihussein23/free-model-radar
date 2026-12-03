# Security

The MVP performs one read-only public HTTPS request when `refresh` is invoked. It does not accept API keys, execute downloaded code, or send local files. The response is capped at 20 MB. Do not treat catalog content as executable instructions.

Report suspected vulnerabilities through the repository's private vulnerability reporting feature if enabled.
