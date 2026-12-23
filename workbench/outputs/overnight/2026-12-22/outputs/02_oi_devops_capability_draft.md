# JOB-20261222-002: OI-devops-capability vs OI-move-infra-layer0 Scope Draft

- **Status:** done
- **Kind:** analyze_files | **Profile:** deep | **Node:** local | **Model:** deepseek-r1:14b
- **Elapsed:** 632.44s | **Gen tok/s:** 2.7
- **Files:** c:\src\move\continuity\items\OI-devops-capability.yaml, c:\src\move\continuity\items\OI-move-infra-layer0.yaml

## Output

### Scope and Boundary Proposal: Separating Cap-Devops (Elastic Specialist Capability) from OI-Move-Infra-Layer0 (Shared Private Infra Workspace)

---

#### 1. **In-Scope / Out-of-Scope Table**

| **Capability/Workspace** | **In-Scope**                                                                 | **Out-of-Scope**                                                                 |
|---------------------------|-------------------------------------------------------------------------------|----------------------------------------------------------------------------------|
| **Cap-Devops (Elastic Specialist Capability)** | - CI/CD pipelines<br>- App packaging<br>- Launcher configurations<br>- Deploy/auth boundaries | - Infrastructure setup and management<br>- Cloud account provisioning          |
| **OI-Move-Infra-Layer0** | - Shared private infrastructure workspace<br>- Cloud service management<br>- Hosted Hermes setup | - CI/CD pipelines<br>- App packaging<br>- Launcher configurations<br>- Deploy/auth boundaries |

---

#### 2. **Privacy Tier & Secret Boundaries**

- **Cap-Devops (Elastic Specialist Capability):**  
  - Privacy Tier: `LAW-06`  
  - Secret Boundaries: `${VAR_NAME}` (e.g., `${CI_CD_SECRET}` for CI/CD pipeline secrets).  

- **OI-Move-Infra-Layer0:**  
  - Privacy Tier: `Tier-2`  
  - Secret Boundaries: `${VAR_NAME}` (e.g., `${CLOUD_ACCOUNT_SECRET}` for cloud account credentials).  

---

#### 3. **Proposed SKILL.md Outline**

**File:** `skill.md`  
**Title:** Separation of Cap-Devops (Elastic Specialist Capability) from OI-Move-Infra-Layer0 (Shared Private Infra Workspace)  

```markdown
# Separation of Cap-Devops (Elastic Specialist Capability) from OI-Move-Infra-Layer0

## Purpose
To clearly define the boundaries and responsibilities between the Cap-Devops (elastic specialist capability) and the OI-Move-Infra-Layer0 (shared private infra workspace) to ensure proper separation of concerns and compliance with privacy and security requirements.

## Scope
- **Cap-Devops (Elastic Specialist Capability):**  
  - Focus on CI/CD, app packaging, and deployment processes.  
  - Manage deploy/auth boundaries and ensure proper isolation of environments.  

- **OI-Move-Infra-Layer0:**  
  - Provide a shared private infrastructure workspace for cloud services and accounts.  
  - Host and manage Hermes-related services.  

## Boundaries
- **Cap-Devops:**  
  - Does not include infrastructure setup or cloud account provisioning.  

- **OI-Move-Infra-Layer0:**  
  - Does not include CI/CD pipelines or application deployment processes.  

## Key Skills
- **Cap-Devops:**  
  - CI/CD expertise (e.g., Jenkins, GitHub Actions).  
  - Application packaging and deployment knowledge.  

- **OI-Move-Infra-Layer0:**  
  - Cloud infrastructure management (e.g., AWS, Azure).  
  - Security and compliance for shared infrastructure.  

## Dependencies
- **Cap-Devops:**  
  - Relies on OI-Move-Infra-Layer0 for underlying infrastructure.  

- **OI-Move-Infra-Layer0:**  
  - Provides foundational services for Cap-Devops.  

## Risks
- Misconfiguration of boundaries leading to overlapping responsibilities.  
- Inadequate separation of secrets and credentials between the two capabilities.  

## Acceptance Criteria
See below for R0 acceptance checks.  
```

---

#### 4. **R0 Acceptance Checks**

1. **Boundary Clarity:**  
   Verify that the separation between Cap-Devops and OI-Move-Infra-Layer0 is clearly defined and documented in the `skill.md` file.

2. **Privacy Compliance:**  
   Ensure that all secrets and sensitive information are properly marked with `${VAR_NAME}` placeholders and adhere to `LAW-06` and `Tier-2` requirements.

3. **Functionality Validation:**  
   Confirm that Cap-Devops can independently manage CI/CD pipelines without relying on OI-Move-Infra-Layer0 for deployment processes, and vice versa.

---

This proposal ensures a clear separation of concerns, adheres to privacy and security standards, and provides a structured foundation for future development and review.
