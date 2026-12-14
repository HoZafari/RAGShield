# Privacy-preserving detection

Findings report rule IDs and severity without echoing matched text. Each rule emits at most one finding per document to bound telemetry size. Critical detections quarantine both trusted and untrusted documents: source trust is not authority to disclose credentials. Lower-severity prompt indicators retain the existing trust-aware decision path.

The scanner is pattern-based, not a complete DLP or semantic security system. Integrators must enforce tenant and classification policy, trusted metadata, output controls, and secure telemetry access. Evaluate false positives and false negatives before deployment.
