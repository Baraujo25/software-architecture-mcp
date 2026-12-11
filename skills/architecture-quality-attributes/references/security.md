# Security

This reference covers security as presented in this guide: the full four-category tactic tree, the authenticate/authorize distinction, JWT (what it is and what it is not), OAuth 2.0 vs OpenID Connect, and the two security patterns, Gatekeeper and federated identity. Security is one of the four primary attributes and one of the five trees you must know.

The recurring rule: JWT, OAuth, OpenID Connect are tools; Gatekeeper and federated identity are patterns; the tactic is always a leaf of the tree below. See [tactics-overview.md](tactics-overview.md) for the full chain.

## 1. Definition and how it is measured

**Use when**: you need to frame a security concern, or distinguish authentication from authorisation.

**Weight.** Security (Seguridad) is a primary attribute together with modifiability, performance and availability ("Security, figure out whether it will be important"). Its tree is one of the "four or five little trees" to study on paper.

**Definition.** This guide does not fix a formal definition of security; it works the attribute through its tactic tree and analogies. The definition based on the three pillars confidentiality, integrity and availability (CIA) comes from other sources and is [BEYOND THIS GUIDE].

**Authenticate vs authorize.**

- Authenticate (Autenticar): being able to say "it is you".
- Authorize (Autorizar): I validate with some mechanism and grant you access to some resource.
- "Two similar things, but not the same."

**Tactic vs security pattern.** "At security level there is the tactic, but there is also the topic of security patterns." The two patterns to study are Gatekeeper and federated identity. JWT and OAuth are tools, not tactics.

**Project constraint example (SmartParking).** The team had to build its own authentication component, "basically like the little example we used with JWT".

**How it is measured.** This guide gives no security measurement scheme or solved security scenario. Response codes from the JWT demo (401, 403) are the observable outcomes used in the examples (see section 6.3).

## 2. Scenario template and worked scenario

**Use when**: you need to justify security as a dominant attribute with a scenario.

```
Stimulus:    <access attempt / request with or without credentials / tampered token>
Artifact:    <entry point, protected service, data store>
Environment: <normal operation / production>
Response:    <authenticate, authorize, reject, record>
Measure:     <rejected / accepted outcome, response code, what is recorded>
```

The following is built from the JWT demo; the structure and measure wording are [ASSUMPTION], the behaviour (403 for missing or invalid token) is from the demo:

| Part | Value |
|---|---|
| Source | An external client (any HTTP client: front end, Postman, another service, a mobile app) |
| Stimulus | Calls a protected endpoint with an altered or expired token |
| Artifact | Protected server (middleware that verifies the token) |
| Environment | Normal operation |
| Response | The signature or expiry check fails and the request is rejected without reaching business logic |
| Measure | 100% of requests with missing, altered or expired tokens rejected with 403 [ASSUMPTION for the percentage] |

How to anchor security to the requirements (Agrotrack): there are six user types, including "external auditors", and each event must record "who registered it and from which origin". Fact -> theory -> conclusion: authenticating each actor before accepting an event gives that traceability, so the entry goes through a Gatekeeper that calls authentication and routes to internal services.

## 3. The complete tactic tree

**Use when**: choosing a security tactic or checking a leaf name and category.

```
SECURITY
├─ Detect attacks (Detectar ataques)
│   ├─ Detect intrusion (Detectar intrusión)
│   ├─ Detect service denial (Detectar denegación de servicio)
│   ├─ Verify message integrity (Verificar integridad de mensajes)
│   └─ Detect message delay (Detectar demora de mensajes)
├─ Resist attacks (Resistir ataques)
│   ├─ Identify actors (Identificar actores)
│   ├─ Authenticate actors (Autenticar actores)
│   ├─ Authorize actors (Autorizar actores)
│   ├─ Limit access (Limitar acceso)
│   ├─ Limit exposure (Limitar exposición)
│   ├─ Encrypt data (Cifrar datos)
│   ├─ Separate entities (Separar entidades)
│   └─ Change default settings (Cambiar la configuración por defecto)
├─ React to attacks (Reaccionar a ataques)
│   ├─ Revoke access (Revocar acceso)
│   ├─ Lock computer (Bloquear la computadora)
│   └─ Inform actors (Informar a los actores)
└─ Recover from attacks (Recuperarse de ataques)
    ├─ Maintain audit trail (Mantener traza de auditoría)
    └─ Restore (Restaurar)   (see also availability)
```

| Category -> Tactic | What it does | Example in a system (from analogies and cases) | Technology / pattern | Trade-off |
|---|---|---|---|---|
| Detect -> Detect intrusion | Detect someone entering who should not | Security guards patrolling | None given | Not stated in this guide |
| Detect -> Detect service denial | Detect denial-of-service | Not given by the source | None given | Not stated in this guide |
| Detect -> Verify message integrity | Check that a message was not altered | Library of compact objects signed with asymmetric keys; "hash, or token signed with public/private key" | JWT (its signature covers integrity) | Not stated in this guide |
| Detect -> Detect message delay | Detect delayed messages | Not given by the source | None given | Not stated in this guide |
| Resist -> Identify actors | Identify who is acting | Not given by the source | None given | Not stated in this guide |
| Resist -> Authenticate actors | "It is you" | Doorman asking for ID; user plus 6-digit code valid 30 s on the phone; CAPTCHA at login; biometric recognition at the door (authenticate and authorize) | Gatekeeper pattern; federated identity pattern (focus on authenticate); OpenID Connect; providers (Auth0, Keycloak, Google, GitHub, Okta) | Gatekeeper: single point of failure and possible bottleneck [ASSUMPTION]; federated: dependency on a third party |
| Resist -> Authorize actors | Grant access to a resource after validating | The ticket you bought gives access to certain areas; "Authorize actors: Security - OAuth2" | JWT ("a tool for the tactic that would be authorize"); OAuth 2.0 | Longer token lifetime: fewer re-logins, larger risk window if a phone is stolen |
| Resist -> Limit access | Restrict who can get in | Only people registered in the booking system enter the pilates room; display cases locked with a key | No specific tool; the Gatekeeper as entry door materialises it [ASSUMPTION] | Not stated in this guide |
| Resist -> Limit exposure | Reduce what is visible or reachable | Safes in a special room; locked display cases; internal services not visible from outside behind a Gatekeeper [ASSUMPTION] | No specific tool | Not stated in this guide |
| Resist -> Encrypt data | Protect confidentiality of data | Passwords stored as hash: "security - encrypt" (established reading) | No specific tool | Not stated in this guide |
| Resist -> Separate entities | Isolate systems or data | Classified system without network connection: "Separate entities, could be limit exposure but not so much" (established reading) | No specific tool | Not stated in this guide |
| Resist -> Change default settings | Do not keep default credentials | Default password: force change at first login (reconstructed from a design exercise) | No specific tool | Not stated in this guide |
| React -> Revoke access | Remove access after an attack | Not given by the source | None given | Not stated in this guide |
| React -> Lock computer | Lock after an attack | Not given by the source | None given | Not stated in this guide |
| React -> Inform actors | Notify actors of an attack | Not given by the source | None given | Not stated in this guide |
| Recover -> Maintain audit trail | Record actions to analyse later | Cameras that record licence plates, verified at month end | "Any logging library, such as Winston" | Not stated in this guide |
| Recover -> Restore | Restore the system after an attack | Not given by the source (see availability) | None given | Not stated in this guide |

Full chain to write: Security -> Resist attacks -> Authenticate actors (tactic), with the Gatekeeper pattern, implemented with JWT or OpenID Connect.

## 4. Requirement phrases that signal this attribute

**Use when**: deciding whether security is a dominant attribute or which security tactic a requirement points at.

| Phrase in the requirements | Reading |
|---|---|
| The requirements speak about trust; many external actors (auditors, clients, producers) | Security -> Resist -> Authenticate / Authorize; Gatekeeper |
| "Authentication providers" or "identity services" listed among external systems | Authentication via external provider fits as a tactic (OpenID Connect); as an ADR only if tied to a dominant attribute |
| Each event must record "who registered it and from which origin" | Authenticate actors (traceability); audit trail |
| Different credentials per profile, weak passwords, hacks, costly user onboarding and removal | Authenticate actors with federated identity (one credential per person, onboarding in one place) |
| Partner entities manage credentials independently, users replicated by hand | Security (authentication) with integrability reading; federated identity |
| 2000 employees on personal phones with intermittent connection who "must authenticate several times a day"; IT considers federated identity | Federated identity (OIDC) with usability/availability trade-off |
| Passwords stored as hash | Encrypt data |
| Signed compact objects between components | Verify message integrity (JWT) |

## 5. Patterns and technologies that realise these tactics

**Use when**: choosing the security pattern or tool after naming the tactic.

### 5.1 Gatekeeper (pattern)

- A more linear scheme than federated identity. The client talks to the gatekeeper (the doorman), which "takes care of calling the authentication services and routing to the internal services".
- In the chain: "it is a pattern, but the tactic would be authentication. You would have authorisation too." Agrotrack chain: Security -> Authentication/Authorisation -> Gatekeeper as entry door for credentials and access control to internal services -> JWT or OpenID Connect ("I want to know who it is and then authenticate").
- Pros and cons: usually summarised only as "it has its pros and cons". Defensible own argument: every request passes through one component (single point of failure and bottleneck, mitigated with copies of computation) [ASSUMPTION]. Internal services not visible from outside also give Limit exposure [ASSUMPTION].

### 5.2 Federated identity (pattern)

- An identity server (IdP) receives the credentials and says "yes, it is you"; the application server lets you through because it trusts that third party. Whoever authenticates is different from whoever authorises, and the client talks to both.
- A full description covers: context and problem, solution, responsibilities of each element (Service, IdP, user) and the trust relationship: the Service trusts tokens signed by the IdP.
- Tactic: the pattern focuses on Authenticate actors.
- Trade-off: dependency on a third party; a new login needs connection to the IdP.

### 5.3 JWT (tool)

- JSON Web Token: information with an electronic signature ("a seal"); if altered, it is no longer valid. It is not encryption: "nothing is encrypted here"; content is base64 and anyone can decode it.
- Three parts separated by dots: Header (JSON in base64 with the signing algorithm); Payload (the claims, usually the user's permissions; very limited information, "not the Bible"); Signature (a hash of the above; tells whether the received token is valid).
- Expiry: validity by time (five minutes, half an hour, a year); "whoever verifies it will say: expired". For demos, use a long expiry so it does not fail while presenting.
- A hardcoded secret is "totally inappropriate", only didactic; the correct way is a file with the private key.
- Signing: the common example is HMACSHA256(base64UrlEncode(header) + "." + base64UrlEncode(payload), secret) with `alg: HS256`. The asymmetric scheme is the usual one: the private key signs, the public key verifies, "as long as I have the public key and trust whoever signed it". Both variants are covered here; in the demo the protected server "has the same key" as the security server. The explicit HS256 vs RS256 comparison and the phrase "with HS256 whoever verifies could also sign" come from other sources [BEYOND THIS GUIDE for those names and phrase].
- Signed means integrity, not confidentiality; it travels over HTTPS (common recommendation). Common use: authentication and authorisation; allows single sign-on.
- JWT "does not authenticate by itself": it is used in the authentication process, carries authorisation and its signature verifies integrity.

### 5.4 OAuth 2.0 vs OpenID Connect

| | OAuth 2.0 | OpenID Connect (OIDC) |
|---|---|---|
| Solves | Authorisation: "what this app can do on behalf of the user" | Identity: "who is who" |
| Emphasis | "Important: authorisation, not authentication" | "The idea is knowing who the user is"; "Sign in with Google" only wants to know who you are |
| Delivers | Access token | Access token and ID token, usually JWT |
| Token format | Opaque | JWT: "the JWT flow we already know, but standardised" |
| Proper use | Web applications; not machine-to-machine between microservices | Login, single sign-on |

- Three layers: Provider (the product giving the login: Auth0, Keycloak, Google, GitHub) contains OIDC (identity), which contains OAuth 2.0 (permissions). OAuth is not Auth0: Auth0 is an Okta product; OAuth is a standard.
- Problem solved: not handing your Google password to an app that is not Google; the app gets a "limited key".
- OAuth 2.0 flow: the client asks to connect -> redirect to the authorization server -> login -> redirect to the callback with a code -> the backend exchanges the code for an access token (server to server, single use) -> with the token, access resources. The app needs a client ID (its "user"), client secret and redirect URI.
- Opaque token vs JWT ("super important"): with JWT (OIDC flow) the receiving server verifies the token and extracts claims. With OAuth the token is opaque: it is used as is and validating it depends on an external service; "you cannot extract anything or validate it; you have to ask a specialised provider".
- Alternative to building your own authenticator: third-party services with free tier (Okta/Auth0), home-made code as in the demo, or another server; "as long as it generates a token I can validate ... that is enough".

### 5.5 SQL injection (practice seen with technology)

With embedded SQL that concatenates parameters, an `or 1=1` in a login "gets in effortlessly". The fix is parameter binding (`$1` in pg, `:variable`/replacements in Sequelize); ORMs provide it and allow native SQL with binding. It has no leaf in the security tactic tree; do not answer "validate input" as a tactic.

## 6. Worked examples

**Use when**: you want a model of a security decision or need to explain the JWT demo.

### 6.1 JWT flow in five steps (federated identity style demo)

The demo was built "as if it were a federated entity": whoever authenticates is different from whoever authorises and the client talks to both.

1. The client sends credentials to the authorisation/security server.
2. The server validates user and password. If unknown: 401 ("I do not know you"). If valid, it signs the token with `jwt.sign(payload, secret, {expiresIn})` (libraries `jsonwebtoken` and `@types/jsonwebtoken`).
3. The client (Axios, Postman, a front end, another service, a mobile app: "any HTTP client") stores the token.
4. The client presents the token in every request, because HTTP is stateless and the token avoids logging in on every request.
5. The protected server verifies: first that it was not tampered with (man in the middle) and has not expired; then "I trust what comes because I have the public key and trust whoever signed it".

### 6.2 Protected-server middleware (illustrative, reconstructed)

```ts
function auth(req: any, res: any, next: () => void) {
  const token = req.headers["authorization"];
  if (!token) return res.sendStatus(403);
  jwt.verify(token, secret, (err: unknown, decoded: any) => {
    if (err) return res.sendStatus(403);
    req.user = decoded; next();
  });
}
```

### 6.3 Demo response codes

| Situation | Code |
|---|---|
| Login with invalid credentials (security service does not authenticate) | 401 |
| Request to protected server without token | 403 ("if you did not send me a token, I will give you 403") |
| Request with invalid, altered or expired token (`jwt.verify` errors) | 403 |
| Valid token | Payload decoded (user, permission), `next()`, request continues |

The general HTTP convention (401 for missing credentials or invalid token, 403 for an authenticated user without permission) is [BEYOND THIS GUIDE]. If needed, describe what the demo did and mention the general convention.

### 6.4 Agrotrack: security tactic with technology

Attribute: security (the requirements speak of trust). Category: Resist attacks. Main tactic: Authenticate actors; Authorize actors as second tactic. How it improves the system: six user types including external auditors; each event records who registered it and from where; authenticating every actor before accepting an event gives that traceability, so entry goes through a Gatekeeper. Technology: OpenID Connect to know who it is (the requirements already name "authentication providers"), JWT to carry permissions between services.

### 6.5 Credential sprawl (design exercise, one possible answer)

An authentication component is robust but requires different credentials per profile, users choose easy passwords, there were hacks, and each onboarding or removal means creating or deleting several credentials. Chain: Security -> Resist attacks -> Authenticate actors, with federated identity (one IdP authenticates once and issues a signed token the systems accept, for example OpenID Connect with JWT); authorisation by role stays in-house using the claims. Gains: one credential per person, onboarding and removal in one place, fewer weak passwords. (-) Dependency on the identity provider and trust relationship; the trade-off in the requirements is robustness (availability) against security and modifiability. Alternatives: harden the in-house component (more team effort); Gatekeeper in front of the systems. MFA and RBAC are not covered in this guide.

### 6.6 TecnoLogística: federated identity ADR (design exercise, one possible answer)

Requirements: 2000 employees with personal phones and intermittent connection who must authenticate several times a day; IT evaluates replacing internal credentials with federated identity (Google, Microsoft); small team; priority usability and access "at any time without problems due to lack of connection".

- Attributes present: usability, availability of access, security, modifiability (team effort), secondary integrability.
- Central trade-off: usability and modifiability win; availability loses because each new login depends on a third party and the network; federation does not improve connectivity.

```
Decision:     authenticate with federated identity (OIDC); keep authorisation and session in-house;
              the backend validates the JWT locally
Chain:        Security -> Resist attacks -> Authenticate actors
Purpose:      lower the small team's effort and avoid re-logins
(+)           less security code, better usability
(-)           a new login is impossible without connection to the IdP; dependency on and trust in a third party;
              long sessions give a larger theft window
Alternatives: internal credentials with long sessions (control, no third party, but the small team maintains it
              and connectivity is not solved) - discarded
Status:       approved
```

Mitigation in this working answer: the valid session continues with graceful degradation if the IdP is down. Refresh tokens and offline-first storage are [BEYOND THIS GUIDE].

Caution: in the Agrotrack exercise the advice was "do not put federated authentication, it has nothing to do with it ... architecture decisions, not design decisions". Reading: an ADR must be an architecture decision tied to the chosen attributes. When the requirements raise federation explicitly (TecnoLogística) the ADR is legitimate; when they only name authentication providers (Agrotrack) it fits as a tactic and as an ADR only if justified by a dominant attribute.

### 6.7 Analogies with established readings

| Analogy | Tactic |
|---|---|
| Doorman asks for ID | Authenticate actors |
| The ticket you bought gives access to certain areas | Authorize actors |
| Only people registered in the booking system enter | Limit access |
| Safes in a special room | Limit exposure |
| Guards patrolling | Detect intrusion |
| Cameras that record licence plates, checked later and fined | Maintain audit trail |
| Biometric access to an employees-only zone | Authenticate and authorize actors |
| Display cases locked with a key | Limit access and limit exposure |

Variant: cameras that filter which plates may enter a motorway "to speed up traffic" have no established reading and were read as Performance -> Control demand, with Security -> Limit access as an argued alternative. Do not answer one problem statement with the reading of the other.

## 7. Pitfalls

**Use when**: reviewing a security design, ADR or tactic list.

- Answering "JWT" or "Gatekeeper" as the tactic. "JWT is not a tactic, it is a tool for the tactic that would be authorize. Do not mix tactic with technology." The Gatekeeper is a pattern; the tactic is authentication.
- Saying "OAuth authenticates": OAuth 2.0 is authorisation; identity comes from OpenID Connect.
- Confusing OAuth with Auth0.
- Putting in an ADR a decision that is not architectural or not tied to the chosen attributes (typical example: federated authentication with no link to the case).
- An ADR without (-): a federated authentication ADR that does not mention third-party dependency and intermittent connection is "the happy story".
- Saying JWT encrypts: it signs; the payload is base64 and can be decoded. So sensitive information never goes in the payload.
- Mixing up the demo codes: failed login 401; missing or invalid token 403.
- Forgetting that JWT "does not authenticate by itself".
- Putting "validate input" in the security tree.
- Hardcoding the secret outside a didactic example.
- Using OAuth for machine-to-machine between microservices.
- Classifying JWT as a tactic for scalability: here JWT is the tool of Authorize actors and the attribute is security.
- Adding salt/bcrypt/argon2 details as core material: the established reading only says hash -> encrypt; the rest is [BEYOND THIS GUIDE].
- Explain well: connect each tactic to a phrase in the requirements (trust, external actors, intermittent connection), name the cost in the (-) and never leave a technology alone.

## 8. Self-check

**Use when**: verifying you can reason about security without notes.

1. **Assign a tactic: doorman with ID; ticket gives access to areas; only registered people enter; safes; guards; cameras recording plates; biometric access; locked display cases.** Authenticate; authorize; limit access; limit exposure; detect intrusion; audit trail (if recorded and checked later); authenticate and authorize; limit access and limit exposure.
2. **A security tactic for the tactics-to-technology step: attribute, how it improves this system, technology.** Security -> Resist attacks -> Authenticate actors (and Authorize actors); many external actors and traceability of who registered each event; Gatekeeper as entry; OpenID Connect and JWT.
3. **Explain the JWT flow with security server and protected server and when the demo returns 401 and 403.** Client sends credentials; invalid gives 401; valid gives a signed token with expiry; client sends it in every request; protected server's middleware rejects missing, invalid, altered or expired tokens with 403; valid tokens are decoded and `next()` continues.
4. **Is JWT a tactic? Does it authenticate? Does it encrypt?** Not a tactic: a tool for Authorize actors. It does not authenticate by itself; its signature verifies integrity. It does not encrypt: content is base64.
5. **OAuth 2.0 vs OpenID Connect, and opaque token vs JWT.** OAuth 2.0: authorisation, opaque access token only the provider can validate. OIDC: identity, access token plus ID token (usually JWT) that the receiver verifies and reads without asking the provider.
6. **Gatekeeper vs federated identity.** Federated: the client talks to the IdP and to the application server; the service trusts tokens signed by the IdP. Gatekeeper: the client talks only to the doorman, which calls authentication and routes to internal services. Both are patterns; the tactic is authenticate; both can use JWT.
7. **Which standard integrates two components securely? Its three parts and why no sensitive data?** JWT: header.payload.signature in base64; header has the algorithm, payload the claims (user, permissions, expiry), signature a hash giving integrity. It is encoded, not encrypted, so anyone intercepting it can read it.
8. **Name a security architecture pattern and the technology it uses.** Gatekeeper with JWT: the client talks only to the gatekeeper, which calls authentication and routes requests to internal services; the tactic is authenticate (and authorize). (-) single point of failure and bottleneck [ASSUMPTION]. Alternative: federated identity with OIDC.
9. **TecnoLogística: attributes, trade-offs, ADR.** Usability, availability of access, security, modifiability, secondary integrability; usability and modifiability win, availability loses (new logins depend on the IdP and network); ADR as in section 6.6.
10. **How is SQL injection prevented and which tactic is it?** Parameter binding; it has no leaf in the tactic tree, so do not answer "validate input".

## 9. Summary in 10 lines

**Use when**: you need a final reminder of security.

1. Tree: Detect, Resist (identify, authenticate, authorize, limit access, limit exposure, encrypt, separate entities, change default settings), React, Recover; "validate input" is not in it.
2. Authenticate = "it is you"; authorize = access to a resource; the everyday analogies map one-to-one to tactics.
3. Chain: Security -> Resist attacks -> Authenticate/Authorize -> Gatekeeper pattern -> JWT or OpenID Connect; never the technology alone.
4. JWT: header.payload.signature in base64, signature as a seal against tampering, optional expiry; signing is not encrypting.
5. JWT is the tool of Authorize actors; it does not authenticate by itself; its signature verifies integrity.
6. Demo: failed login 401; missing or invalid token 403; the general HTTP convention is [BEYOND THIS GUIDE].
7. HS256 with shared secret is the common example; private/public is "the usual"; the explicit HS256 vs RS256 comparison comes from other sources.
8. OAuth 2.0 is authorisation with an opaque token; OIDC is identity with a verifiable JWT ID token; OAuth is not Auth0.
9. Gatekeeper and federated identity are patterns; adding federation without a link to the case is an error, and its ADR carries third-party dependency as (-).
10. SQL injection is prevented with parameter binding and has no leaf in the tactic tree.
