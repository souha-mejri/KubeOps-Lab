## Container and Dependency Security Scanning

KubeOps Lab integrates **Trivy**, an open-source security scanner developed by Aqua Security, to identify vulnerabilities in container images and project dependencies, as well as potentially exposed secrets.

### Security Checks

- **Container Image Scanning:** identifies known vulnerabilities in Docker images.
- **Filesystem Scanning:** checks project files and dependencies for vulnerabilities.
- **Secret Scanning:** detects potentially exposed credentials and sensitive information.
- **Severity Filtering:** focuses on HIGH and CRITICAL findings.

### Local Security Scanning

Scan a Docker image:

```bash
sudo trivy image --severity HIGH,CRITICAL python:3.12-alpine
```

Scan the project filesystem:

```bash
trivy fs --scanners vuln,secret .
```

Filter HIGH and CRITICAL findings:

```bash
trivy fs --scanners vuln,secret --severity HIGH,CRITICAL .
```

### Security Scan Results

#### Trivy Filesystem Scan

![Trivy Filesystem Scan](docs/screenshots/trivy-filesystem-scan.png)

#### Docker Image Vulnerability Scan

The Docker image scan identified 22 vulnerabilities, including 16 HIGH severity findings, illustrating the importance of continuous vulnerability assessment.

![Trivy Vulnerability Scan](docs/screenshots/trivy-vulnerabilities.png)

### CI/CD Security Integration

Trivy is integrated into the GitHub Actions workflow to automate security checks during development.

The configured scanner and severity thresholds determine which findings are reported and whether the pipeline fails.
