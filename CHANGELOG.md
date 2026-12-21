# Changelog

Generated from Git history by `python scripts/generate_changelog.py`.
Release dates use UTC. Each release lists non-merge commits that changed
files other than CHANGELOG.md, ordered by UTC author time, newest first.

## [0.8.5](https://github.com/call518/DeciFlow-AI-Decision/compare/0.8.4...0.8.5) - 2026-12-21

- feat: replace native Ollama with an OpenAI-compatible AI provider and add a searchable model picker ([400877f](https://github.com/call518/DeciFlow-AI-Decision/commit/400877fe91f33c46cae36087a46029996db609b3))
- feat: show skipped-data ratios and on-demand Realtime backlog ([1eb3fbc](https://github.com/call518/DeciFlow-AI-Decision/commit/1eb3fbc107a8341114498781a3fdd1ba0c9fa111))

## [0.8.4](https://github.com/call518/DeciFlow-AI-Decision/compare/0.8.3...0.8.4) - 2026-12-21

- feat: add Realtime processing policies and fix per-file source filters ([5c699f9](https://github.com/call518/DeciFlow-AI-Decision/commit/5c699f90af643db5c9a2bf41b0362fa5025f8d13))

## [0.8.3](https://github.com/call518/DeciFlow-AI-Decision/compare/0.8.2...0.8.3) - 2026-12-20

- feat: support Ollama and OpenAI for AI assistance and improve Criteria sampling ([a114c50](https://github.com/call518/DeciFlow-AI-Decision/commit/a114c505443f72110ed370fbe91b1776bfd3dea9))

## [0.8.2](https://github.com/call518/DeciFlow-AI-Decision/compare/0.8.1...0.8.2) - 2026-12-20

- feat: add Korean and English UI localization, improve configuration editing and customize result cards ([1c4eba9](https://github.com/call518/DeciFlow-AI-Decision/commit/1c4eba9231d9086b26c3c4c0cca577e6f03f548a))

## [0.8.1](https://github.com/call518/DeciFlow-AI-Decision/compare/0.8.0...0.8.1) - 2026-12-20

- ci: enforce uv lockfile consistency and add Chrome UI regression tests ([8f99275](https://github.com/call518/DeciFlow-AI-Decision/commit/8f9927546b8d39f3ca58113542452354aea9e878))
- style(ui): refine Agree With All button and review status layout ([deaacb6](https://github.com/call518/DeciFlow-AI-Decision/commit/deaacb6bfc10cc921f30eab03815d666e263b2b2))
- Update .gitignore for excluding reports directory ([a340d23](https://github.com/call518/DeciFlow-AI-Decision/commit/a340d23830d170e6b647cd52739297579e477573))
- feat(phase-3-04): benchmark Laya stream latency through SQLite with simulated Action delays ([be31dc3](https://github.com/call518/DeciFlow-AI-Decision/commit/be31dc31a7c1c2ae630e33d7984029e93288aba8))
- feat(phase-3-03): compare paired Criteria on labeled Laya cases ([35ac186](https://github.com/call518/DeciFlow-AI-Decision/commit/35ac18609b45b2fa1b922ec0db8a502229078410))
- feat(phase-3-02): track human agreement and corrections separately from AI review flags ([f291e21](https://github.com/call518/DeciFlow-AI-Decision/commit/f291e214267a6c6465dca200e2a9fa6c603c4b70))
- feat(phase-3-01): preview one Task sample and confirm a decision without Actions ([ae8670c](https://github.com/call518/DeciFlow-AI-Decision/commit/ae8670c95257d3647f50ebf5ceaaf09e13a4e07c))
- perf(phase-2-04): batch latest run lookups and map active Tasks once ([664a03d](https://github.com/call518/DeciFlow-AI-Decision/commit/664a03d2511c2263565b9b6c2244f0336d6cc27c))
- feat(phase-2-03): search and page through older Task runs ([5b5af04](https://github.com/call518/DeciFlow-AI-Decision/commit/5b5af049d096f104d0f14db92f2d092d8ce8c620))
- feat(phase-2-02): filter Action outcomes and open failures from run totals ([37e2353](https://github.com/call518/DeciFlow-AI-Decision/commit/37e23533298c9cf3246aa865d80e2cefac978e98))
- feat(phase-2-01): prevent stale Source, Criteria and Action saves ([42c725f](https://github.com/call518/DeciFlow-AI-Decision/commit/42c725f657b33939e5d842b2ce75af3fec90b8bd))
- ci(phase-1-06): run UI regression tests on pushes and releases ([d8b4a62](https://github.com/call518/DeciFlow-AI-Decision/commit/d8b4a62fa01ed18f359f5c3cc7601d2903c81e89))
- docs(phase-1-05): correct typed review and export API examples ([a2c1008](https://github.com/call518/DeciFlow-AI-Decision/commit/a2c10086006903f847a5d47297d18e9c899a7912))
- fix(phase-1-04): preserve final Action errors and clarify environment readiness ([de266bf](https://github.com/call518/DeciFlow-AI-Decision/commit/de266bfc341c3091e33e0e098750505c5a3f97cd))
- fix(phase-1-03): guard unsaved editor changes during navigation ([7aa05a8](https://github.com/call518/DeciFlow-AI-Decision/commit/7aa05a82751817df9c5f2f097c06cb57b4da518b))
- fix(phase-1-02): preserve task focus on refresh and guide first runs ([c439731](https://github.com/call518/DeciFlow-AI-Decision/commit/c439731ac18490205a7b006a4cce237f46d5167d))
- fix(phase-1-01): restore mobile navigation and wrap task controls ([8b35f36](https://github.com/call518/DeciFlow-AI-Decision/commit/8b35f36d459d64f5d144fbb60f1a4ca8115d3457))

## [0.8.0](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.9...0.8.0) - 2026-12-20

- docs: showcase DeciFlow use cases, key features, and AI engine performance ([77e6acb](https://github.com/call518/DeciFlow-AI-Decision/commit/77e6acb2e756227c643392d35899881d0edb72af))
- chore: rename Docker Compose project and clarify OAuth2-Proxy management ([527e312](https://github.com/call518/DeciFlow-AI-Decision/commit/527e3126231feef1770d5de1f0c95c92a87f98c7))
- Update uv.lock ([58d49a3](https://github.com/call518/DeciFlow-AI-Decision/commit/58d49a36ac1098d226cf30eb6ffbfdb073c978ac))
- deps(deps-dev): bump laya from 0.5.12 to 0.6.0 ([319a0fe](https://github.com/call518/DeciFlow-AI-Decision/commit/319a0fe2cf907980cd643cf37838bea610cf2746))

## [0.7.9](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.8...0.7.9) - 2026-12-11

- feat(release): generate changelog from release tags ([e0751f6](https://github.com/call518/DeciFlow-AI-Decision/commit/e0751f6496675859b132e9bc1d96ab0a2e3e76ba))
- fix(release): order release notes by UTC author time ([cec4bd4](https://github.com/call518/DeciFlow-AI-Decision/commit/cec4bd48037a4dcd17d0d89ae24d51f8f7e52b8b))
- docs: update PyPI publishing instructions after repository rename ([8adf324](https://github.com/call518/DeciFlow-AI-Decision/commit/8adf3242a2be86820bb3e4863157a80d84bf3f7e))

## [0.7.8](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.7...0.7.8) - 2026-12-10

- test: isolate Starlette app state to fix pytest 9.2 teardown ([3c4b525](https://github.com/call518/DeciFlow-AI-Decision/commit/3c4b5257aa1e512887d6a74c280e13e850f9f7ee))

## [0.7.7](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.6...0.7.7) - 2026-12-10

- deps(deps-dev): bump laya from 0.5.5 to 0.5.12 ([5010a63](https://github.com/call518/DeciFlow-AI-Decision/commit/5010a631354f812b4a4647cb097fc2a555f03617))
- deps(deps): update uvicorn requirement from \>=0.54.0 to \>=0.55.0 ([61cb700](https://github.com/call518/DeciFlow-AI-Decision/commit/61cb700199693219cdf3870a2c60e0a8225c981f))
- deps(deps): update asyncssh requirement from \>=2.24.1 to \>=2.24.2 ([b9dd775](https://github.com/call518/DeciFlow-AI-Decision/commit/b9dd775697c86290823dc61cf24c3faf81cfc740))
- build(deps): bump filelock from 4.2.1 to 4.3.0 ([9eab4d0](https://github.com/call518/DeciFlow-AI-Decision/commit/9eab4d0b61758093d99776f3027fdb5808fb095f))

## [0.7.6](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.5...0.7.6) - 2026-12-04

- deps(deps-dev): bump laya from 0.4.31 to 0.5.5 ([a4d0fc7](https://github.com/call518/DeciFlow-AI-Decision/commit/a4d0fc73ac761e7041da15ecbf56a3493297a73c))
- deps(deps): update httpx requirement from \>=0.28.1 to \>=0.29.0 ([ca23bcc](https://github.com/call518/DeciFlow-AI-Decision/commit/ca23bcc0e4630aad2d592cc778ceae9985d7e393))
- deps(deps-dev): update ruff requirement from \>=0.17.5 to \>=0.17.6 ([9940212](https://github.com/call518/DeciFlow-AI-Decision/commit/994021253b28307aefc7ad082fd5ceb6c9593274))
- deps(deps-dev): update anyio requirement from \>=4.15.1 to \>=4.16.0 ([b6e779b](https://github.com/call518/DeciFlow-AI-Decision/commit/b6e779b2d3c4206c7a480e402d1c5a959779a5a0))
- deps(deps-dev): update ruff requirement from \>=0.17.4 to \>=0.17.5 ([8d8ecb1](https://github.com/call518/DeciFlow-AI-Decision/commit/8d8ecb173d1e960fc64e048d3c98a9c5cc707890))
- deps(deps): update croniter requirement from \>=6.2.4 to \>=7.0.0 ([a30c445](https://github.com/call518/DeciFlow-AI-Decision/commit/a30c44537c45cfdc5246638bad0aedd95bf26ff0))
- deps(deps-dev): bump laya from 0.4.26 to 0.4.31 ([3d29aa8](https://github.com/call518/DeciFlow-AI-Decision/commit/3d29aa89d37eb1a05bfef86284885ebb28da50d1))
- deps(deps-dev): update pytest requirement from \>=9.1.1 to \>=9.2.0 ([c32efc9](https://github.com/call518/DeciFlow-AI-Decision/commit/c32efc9f6f2953732edfbfd731d8d971c7835219))
- deps(deps): update pre-commit requirement from \>=4.6.2 to \>=4.7.0 ([bb9b5ba](https://github.com/call518/DeciFlow-AI-Decision/commit/bb9b5ba0cc111a6e07626421813ccfb3e0580c8d))
- build(deps): bump opentelemetry-api from 1.45.1 to 1.45.2 ([5a59545](https://github.com/call518/DeciFlow-AI-Decision/commit/5a59545cbad1e63a4af17cb2f30b9678707f4d75))
- deps(deps-dev): bump laya from 0.4.17 to 0.4.26 ([656c3cb](https://github.com/call518/DeciFlow-AI-Decision/commit/656c3cbb78ef80b33f59574a865c7fd6cbc43e33))
- deps(deps): update starlette requirement from \>=1.7.0 to \>=1.10.0 ([5ae4e6e](https://github.com/call518/DeciFlow-AI-Decision/commit/5ae4e6eb4d29c997f1dbf21a95fc07cce4af24ca))
- deps(deps): bump pyarrow from 26.0.0 to 26.0.1 ([d5d25af](https://github.com/call518/DeciFlow-AI-Decision/commit/d5d25afacbdb4d167dcf2590ceef88bf82ec2fe4))
- deps(deps-dev): update ruff requirement from \>=0.16.10 to \>=0.17.4 ([a87b13e](https://github.com/call518/DeciFlow-AI-Decision/commit/a87b13ee021d70753ca0a04a6c846fac13683783))
- Improve README product introduction ([60014ae](https://github.com/call518/DeciFlow-AI-Decision/commit/60014ae9953f68eb3b450c339f3ac74a1db9dab1))
- Clarify DeciFlow's product positioning ([3aaf48a](https://github.com/call518/DeciFlow-AI-Decision/commit/3aaf48a07a2306985b305056867b5b0e72e2d0a6))
- Update Demo Video URL ([8300414](https://github.com/call518/DeciFlow-AI-Decision/commit/83004144a3217e69ca5499e1f8f64d8848ff74b3))
- deps(deps-dev): bump hatchling from 1.32.4 to 1.33.0 ([e6996a9](https://github.com/call518/DeciFlow-AI-Decision/commit/e6996a97c5b4f83c68dfadde0acb3dd500c999ee))
- deps(deps-dev): bump laya from 0.4.13 to 0.4.17 ([3e2a420](https://github.com/call518/DeciFlow-AI-Decision/commit/3e2a42040ed99742c20da77151a90c72f28ad520))

## [0.7.5](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.4...0.7.5) - 2026-11-01

- feat: track paused time per run and add Task Monitor Run/Stop controls ([8807ed8](https://github.com/call518/DeciFlow-AI-Decision/commit/8807ed8fcc279e70f826be22093ad609f41c47a1))
- feat: display source paths above input on result cards ([7625fe9](https://github.com/call518/DeciFlow-AI-Decision/commit/7625fe9624d4d6ddda30eab91fa18fa9b8fb4ec6))

## [0.7.4](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.3...0.7.4) - 2026-11-01

- test: isolate server startup storage paths to fix CI permissions ([f85659b](https://github.com/call518/DeciFlow-AI-Decision/commit/f85659bab023b0eb69d383650e0a6acde7e3cb33))
- feat: unify configuration through DECIFLOW\_ENV\_PATH ([3293dca](https://github.com/call518/DeciFlow-AI-Decision/commit/3293dca466906966f2a47d2313d269e892ac6852))
- docs: clarify CLI, direct server, and Compose startup differences ([e26d978](https://github.com/call518/DeciFlow-AI-Decision/commit/e26d9789d1d76fe43db5e6f6a5ef1cae6990b339))
- feat: open AI Analysis in a movable, resizable popup ([3d29af6](https://github.com/call518/DeciFlow-AI-Decision/commit/3d29af6d468e9a4cd6f65de0772a81532efa86f9))
- feat: clarify AI review wording and add analysis metadata ([9f736a8](https://github.com/call518/DeciFlow-AI-Decision/commit/9f736a8f4e41b3a47ffdfc0b56ef57306b6aab26))

## [0.7.3](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.2...0.7.3) - 2026-11-01

- feat: add on-demand AI result analysis and fix Criteria count test ([eb78b6a](https://github.com/call518/DeciFlow-AI-Decision/commit/eb78b6af392d648a49d90f0834d16d61d16148a1))

## [0.7.2](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.1...0.7.2) - 2026-11-01

- feat: add Pause and Resume control to Task Monitor ([04cf413](https://github.com/call518/DeciFlow-AI-Decision/commit/04cf413dda656ea7583e5daf0938ff1aba1f9a4b))
- refactor: remove network analysis sample and tcpdump dependency ([91fd035](https://github.com/call518/DeciFlow-AI-Decision/commit/91fd03511576054c3b5094fc96e19f27aaecb890))
- refactor: standardize result input field as input ([85576f1](https://github.com/call518/DeciFlow-AI-Decision/commit/85576f1cfada749310487564d761b8ee18a8c850))

## [0.7.1](https://github.com/call518/DeciFlow-AI-Decision/compare/0.7.0...0.7.1) - 2026-10-30

- Update LICENSE ([9acf819](https://github.com/call518/DeciFlow-AI-Decision/commit/9acf819eee4835102415509dbef2b0527f10d6e1))
- deps(deps-dev): bump hatchling from 1.27.0 to 1.32.4 ([1dff781](https://github.com/call518/DeciFlow-AI-Decision/commit/1dff781b7f6198eb20dc91e7dc53b463ef5c3ed1))
- deps(deps): bump pyarrow from 23.0.1 to 26.0.0 ([145578e](https://github.com/call518/DeciFlow-AI-Decision/commit/145578ebfcb6718f2e45d6048af40f57e2c5ac1e))
- deps(deps-dev): bump laya from 0.4.8 to 0.4.13 ([8c8cf3d](https://github.com/call518/DeciFlow-AI-Decision/commit/8c8cf3d2a16d4576466cee4816c8780f1a16afbd))

## [0.7.0](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.9...0.7.0) - 2026-10-25

- chore(deps): bump filelock from 4.1.0 to 4.2.1 ([5c435b4](https://github.com/call518/DeciFlow-AI-Decision/commit/5c435b4a8dae6d4a742d38a0875d18f18404976d))
- chore(deps): bump virtualenv from 21.14.9 to 21.14.13 ([f36686a](https://github.com/call518/DeciFlow-AI-Decision/commit/f36686ae12da6513306d0e01717890454fb3fdc8))
- chore(deps): bump setuptools from 84.0.0 to 84.1.0 ([4899d3f](https://github.com/call518/DeciFlow-AI-Decision/commit/4899d3f05be182f5c2625f8bbb5e6fd8ba180e5f))

## [0.6.9](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.8...0.6.9) - 2026-10-25

- feat: include source and processing hosts in analysis results ([5052948](https://github.com/call518/DeciFlow-AI-Decision/commit/505294885a023fd5ba27e49ced03eca9588c7de6))
- docs: clarify demo input files and simplify installation headings ([8c2336e](https://github.com/call518/DeciFlow-AI-Decision/commit/8c2336ea0640af5d51e4057900340c09aaec6449))

## [0.6.8](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.7...0.6.8) - 2026-10-25

- test: update Compose assertions for UI origin protection ([02296d0](https://github.com/call518/DeciFlow-AI-Decision/commit/02296d013ba4028b75c4ee58fa857b25484d8dd5))

## [0.6.7](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.6...0.6.7) - 2026-10-25

- fix: simplify installation and allow same-origin API access ([9df05a8](https://github.com/call518/DeciFlow-AI-Decision/commit/9df05a87c7aca147c725602f85711b723652e83b))
- docs: improve OAuth2-Proxy file preparation and validation ([f2c69d5](https://github.com/call518/DeciFlow-AI-Decision/commit/f2c69d5565ee31c29fd0f8161f6d15154695e38a))

## [0.6.6](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.5...0.6.6) - 2026-10-24

- feat: publish GitHub Releases after successful PyPI uploads ([70d1628](https://github.com/call518/DeciFlow-AI-Decision/commit/70d1628f4593eeb3b88db3aa1a0f6d19a613ffc6))

## [0.6.5](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.4...0.6.5) - 2026-10-24

- fix: clarify proxy setting validation to address CodeQL false positives ([507933c](https://github.com/call518/DeciFlow-AI-Decision/commit/507933c94e167e6d4aa32fa9906029c4102eae68))
- feat!: rename the CLI run command to start ([a4c21b9](https://github.com/call518/DeciFlow-AI-Decision/commit/a4c21b9391dd28ddda1dc2fc1d0f61228d09e3a9))
- fix: deduplicate daemon logs and improve operational diagnostics ([54557db](https://github.com/call518/DeciFlow-AI-Decision/commit/54557dbe5f4a5fb0880dd2bf88073a551cb406a2))

## [0.6.4](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.3...0.6.4) - 2026-10-23

- test: fix timing races in file-following tests ([0271dda](https://github.com/call518/DeciFlow-AI-Decision/commit/0271dda48532b69c1556e9b4abdf536c88ca9d22))

## [0.6.3](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.2...0.6.3) - 2026-10-23

- fix: prevent sensitive data exposure in configuration diagnostics ([42e3e81](https://github.com/call518/DeciFlow-AI-Decision/commit/42e3e81da67e83857281b9f4388aea26078547cc))

## [0.6.2](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.1...0.6.2) - 2026-10-23

- fix: handle control socket disconnects during daemon shutdown ([2955d93](https://github.com/call518/DeciFlow-AI-Decision/commit/2955d93597e97dc03b21e8317429a574b23a42e5))
- chore(deps): bump certifi from 2026.7.22 to 2026.10.19 ([521e979](https://github.com/call518/DeciFlow-AI-Decision/commit/521e9799c4a9efe12daa9434735f61f404810c12))
- chore(deps): bump virtualenv from 21.14.6 to 21.14.9 ([0dacd60](https://github.com/call518/DeciFlow-AI-Decision/commit/0dacd601636c2154c7d1802ccec511ba2b5bf0c9))

## [0.6.1](https://github.com/call518/DeciFlow-AI-Decision/compare/0.6.0...0.6.1) - 2026-10-23

- feat: add daemon execution and CLI process management ([bb569a2](https://github.com/call518/DeciFlow-AI-Decision/commit/bb569a222301492f1450b31c45602aa48c65ba74))
- docs: align the primary quick start with recommended PyPI installation ([97fb7bf](https://github.com/call518/DeciFlow-AI-Decision/commit/97fb7bfd89baafd80912effabeeae1dbcd803b1b))
- docs: present PyPI installation as the standard user workflow ([3eb76c1](https://github.com/call518/DeciFlow-AI-Decision/commit/3eb76c12129685ffa96e5bc6f3653ddc47eca9c2))

## [0.6.0](https://github.com/call518/DeciFlow-AI-Decision/compare/0.5.6...0.6.0) - 2026-10-23

- test: fix Compose policy checks across Docker Compose versions ([7e65ea1](https://github.com/call518/DeciFlow-AI-Decision/commit/7e65ea103ecb7caf4bc7abe528dd1f3713d96282))
- test: fix CI failures caused by local environment dependencies ([3134200](https://github.com/call518/DeciFlow-AI-Decision/commit/3134200117309922e7d1a7eaad637014d16510c6))
- feat: add uv tool installation and tag-based PyPI publishing ([d4c7a48](https://github.com/call518/DeciFlow-AI-Decision/commit/d4c7a4822a14060c6519aea00fc9694096ef6060))
- ci: run pytest on push with Python 3.11 and 3.12 ([067edf2](https://github.com/call518/DeciFlow-AI-Decision/commit/067edf245a85261b9ba2f7f4690f5fb7f1c386f5))

## [0.5.6](https://github.com/call518/DeciFlow-AI-Decision/compare/0.5.5...0.5.6) - 2026-10-22

- test: fix pytest failures and automate OAuth2-Proxy test setup ([3d27de6](https://github.com/call518/DeciFlow-AI-Decision/commit/3d27de633f670263ca9521c8900f650c4fa47630))

## [0.5.5](https://github.com/call518/DeciFlow-AI-Decision/compare/0.5.4...0.5.5) - 2026-10-22

- fix: apply Decision filters to result cards only ([1183aab](https://github.com/call518/DeciFlow-AI-Decision/commit/1183aabb85f62b7982bda0d58bc46ed2c1c77912))

## [0.5.4](https://github.com/call518/DeciFlow-AI-Decision/compare/0.5.3...0.5.4) - 2026-10-22

- feat: add Decision value filtering for results and Overview charts ([7450c56](https://github.com/call518/DeciFlow-AI-Decision/commit/7450c56d54f1531204d243195665eb706a70f18b))

## [0.5.3](https://github.com/call518/DeciFlow-AI-Decision/compare/0.5.2...0.5.3) - 2026-10-21

- feat: display authenticated account with a sign-out dropdown ([e16e1b4](https://github.com/call518/DeciFlow-AI-Decision/commit/e16e1b41e1c81d7ec2db5383df070096f2ecfc27))

## [0.5.2](https://github.com/call518/DeciFlow-AI-Decision/compare/0.5.1...0.5.2) - 2026-10-21

- feat: make OAuth2-Proxy optional for Docker and native deployments ([dc094d4](https://github.com/call518/DeciFlow-AI-Decision/commit/dc094d46e4c2024d038d24b7e8e5869670e1b1a1))
- docs: move native setup into dedicated English and Korean guides ([058a8d8](https://github.com/call518/DeciFlow-AI-Decision/commit/058a8d858d86dc84cc24d81b61b895ad14eb4471))
- feat: secure default Docker deployment with OAuth2-Proxy ([6ef7728](https://github.com/call518/DeciFlow-AI-Decision/commit/6ef7728e5b3e9497e8d8c6feb10914c0be25e225))

## [0.5.1](https://github.com/call518/DeciFlow-AI-Decision/compare/0.5.0...0.5.1) - 2026-10-21

- fix: move Action error output into collapsible details ([5c18a4a](https://github.com/call518/DeciFlow-AI-Decision/commit/5c18a4aa360c03f04784ad7e92a56acf166da97e))

## [0.5.0](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.9...0.5.0) - 2026-10-21

- feat(ui): streamline result filters with a cascading menu ([c1fd53a](https://github.com/call518/DeciFlow-AI-Decision/commit/c1fd53a90f9884cd277cf728e78a71effcfeb0ed))
- fix: apply result filters to Overview chart aggregates ([2dbc19b](https://github.com/call518/DeciFlow-AI-Decision/commit/2dbc19bf91b556a2f949ca1feafee1a236b6fa15))
- docs: add YouTube demo links to English and Korean READMEs ([a77086e](https://github.com/call518/DeciFlow-AI-Decision/commit/a77086e68eb88e8bc3b1e9190bddfb261e7b6a01))

## [0.4.9](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.8...0.4.9) - 2026-10-20

- feat: unify AI Criteria authoring and improve input previews ([8f05212](https://github.com/call518/DeciFlow-AI-Decision/commit/8f0521218946b264d2ec669be60a09d9ede1af0a))

## [0.4.8](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.7...0.4.8) - 2026-10-20

- style: emphasize chart context and keep the Decision dropdown visible ([054468a](https://github.com/call518/DeciFlow-AI-Decision/commit/054468a48d74a373708cbe493ce0df1941926e4c))
- feat: add HDFS sources and improve Criteria authoring and view persistence ([6762f2a](https://github.com/call518/DeciFlow-AI-Decision/commit/6762f2a488190fcac15d869eea84e205862f92c0))

## [0.4.7](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.6...0.4.7) - 2026-10-20

- fix: clarify SSH connection feedback and Source path display ([6e9f10f](https://github.com/call518/DeciFlow-AI-Decision/commit/6e9f10f1d0b4e7c7e5e719465e312be312b187bb))
- fix: restore saved chart defaults on reload and show review counts ([3489b62](https://github.com/call518/DeciFlow-AI-Decision/commit/3489b62b53f901132290c3fc464c3440595fb039))

## [0.4.6](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.5...0.4.6) - 2026-10-19

- style: compact run metadata and strengthen summary card backgrounds ([b7e82ad](https://github.com/call518/DeciFlow-AI-Decision/commit/b7e82ad46e4aa615b9f3012599736429393248ed))

## [0.4.5](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.4...0.4.5) - 2026-10-19

- feat: separate result filtering from decision display settings ([a9dd67a](https://github.com/call518/DeciFlow-AI-Decision/commit/a9dd67a3c3d9645a6a1322dbf3390fc8b96bdcff))
- style: refresh sidebar branding and footer layout ([21d8716](https://github.com/call518/DeciFlow-AI-Decision/commit/21d87164490c018aaf41d7d6bcfc311e7d285d06))
- fix: prevent Gitleaks false positives for UUID identifiers ([c915b0b](https://github.com/call518/DeciFlow-AI-Decision/commit/c915b0bd70794f7f71b61b52fad3355db5b17fe8))
- feat: use UUIDs for Criteria identity and expose IDs in View and Edit ([aa760f1](https://github.com/call518/DeciFlow-AI-Decision/commit/aa760f1d46236017336289bcfc8f164dde3be1a8))

## [0.4.4](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.3...0.4.4) - 2026-10-19

- docs: define development-stage compatibility policy and align guides ([a4e00b3](https://github.com/call518/DeciFlow-AI-Decision/commit/a4e00b34286ba61074772ac2d7b85b10520f86c8))

## [0.4.3](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.2...0.4.3) - 2026-10-19

- refactor!: unify typed criteria and remove legacy compatibility paths ([30b68f2](https://github.com/call518/DeciFlow-AI-Decision/commit/30b68f20059b483dd75143e3aa3b183c7179f4c7))

## [0.4.2](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.1...0.4.2) - 2026-10-19

- feat: add runtime configuration overrides and DeciFlow restart ([4a827c9](https://github.com/call518/DeciFlow-AI-Decision/commit/4a827c9f6315f6e3d29525ac3dc38a927bfa6411))
- feat: expand AI criteria sampling and add result scroll controls ([dce5ee9](https://github.com/call518/DeciFlow-AI-Decision/commit/dce5ee96587472905cad7cfc1773d2d6b38c2e44))
- feat(results): add response diagnostics and simplify result cards ([524f583](https://github.com/call518/DeciFlow-AI-Decision/commit/524f583942706011852b5ebffdd465fe02063876))

## [0.4.1](https://github.com/call518/DeciFlow-AI-Decision/compare/0.4.0...0.4.1) - 2026-10-19

- feat(criteria): unify profile management and add local government QnA sample ([d1f2f52](https://github.com/call518/DeciFlow-AI-Decision/commit/d1f2f5211493c8b678f1d74bb772f52dbb70a5f4))
- feat(decisions): separate chart defaults from per-decision uncertainty ([c376f2d](https://github.com/call518/DeciFlow-AI-Decision/commit/c376f2d2ed530696948ae31b0e3442e6928ce02e))
- deps(deps-dev): bump laya from 0.4.1 to 0.4.8 ([d6ba444](https://github.com/call518/DeciFlow-AI-Decision/commit/d6ba4444ef53caf36e5c4c1bb50246adfa343b74))

## [0.4.0](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.9...0.4.0) - 2026-10-18

- feat(ui): show all decisions and add completion-based result numbers ([01d3361](https://github.com/call518/DeciFlow-AI-Decision/commit/01d33610ee3a6363b3e870fe448d9dd3b17c99f8))
- feat: check engine reachability on page load without inference ([001650e](https://github.com/call518/DeciFlow-AI-Decision/commit/001650e2b2104329b1462c2095b51d320eeed1ae))

## [0.3.9](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.8...0.3.9) - 2026-10-18

- fix: clear stale result cards when starting an empty run ([a46e867](https://github.com/call518/DeciFlow-AI-Decision/commit/a46e8670c6a3fec8ba11594cd861139222dcf9a9))

## [0.3.8](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.7...0.3.8) - 2026-10-18

- feat: add optional AI-assisted Criteria authoring ([f0e8de2](https://github.com/call518/DeciFlow-AI-Decision/commit/f0e8de2e78585fbbd319bac5c98414a216ca1b49))
- feat: expand VOC samples and improve result filtering and visibility ([e60b246](https://github.com/call518/DeciFlow-AI-Decision/commit/e60b246732c32ef64287df8bc9507ea95d929a4c))
- docs: refresh README introduction and architecture placement ([8d56994](https://github.com/call518/DeciFlow-AI-Decision/commit/8d569947757c7fa447e1c6df597568f2ea262a9e))

## [0.3.7](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.6...0.3.7) - 2026-10-17

- fix: avoid duplicate decision cards in result details ([95a1ebe](https://github.com/call518/DeciFlow-AI-Decision/commit/95a1ebe242c714f958530d2d04ad9d96e70e368e))

## [0.3.6](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.5...0.3.6) - 2026-10-17

- fix: streamline task monitoring and deduplicate VOC samples ([0396998](https://github.com/call518/DeciFlow-AI-Decision/commit/0396998510e54e57c89c434708d107a4b471c1aa))

## [0.3.5](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.4...0.3.5) - 2026-10-17

- feat: add VOC decision workflows and durable task execution ([24c78bd](https://github.com/call518/DeciFlow-AI-Decision/commit/24c78bd23a8d086fcca9251ec58511a0f708e580))
- Update .gitignore ([9c49612](https://github.com/call518/DeciFlow-AI-Decision/commit/9c49612723e3b39122f87423f0f94f99742c8de6))
- Delete .gitmodules ([b8be462](https://github.com/call518/DeciFlow-AI-Decision/commit/b8be462c12f0bf560ee3bcce30a54c66295c24af))

## [0.3.4](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.3...0.3.4) - 2026-10-16

- docs: update DeciFlow architecture diagram ([2d010a7](https://github.com/call518/DeciFlow-AI-Decision/commit/2d010a76a5555e19d6d3fbe448da257a063fc20a))
- test: replace HTML tag stripping with static heading text extraction ([1675938](https://github.com/call518/DeciFlow-AI-Decision/commit/16759384f4e9c35684189ac4181619c70b9f2cef))

## [0.3.3](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.2...0.3.3) - 2026-10-16

- docs: refine agent guidelines and update architecture diagram ([e9d1388](https://github.com/call518/DeciFlow-AI-Decision/commit/e9d1388573368cca57491cdea4edaab59290276b))
- feat: unify SQLite storage and UUID-based resource management ([e7dbb2c](https://github.com/call518/DeciFlow-AI-Decision/commit/e7dbb2c9ea035ef108b5d7488a75c84ebbeca646))

## [0.3.2](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.1...0.3.2) - 2026-10-16

- feat: improve persistent results, task management, monitoring, and review exports ([c8c750c](https://github.com/call518/DeciFlow-AI-Decision/commit/c8c750c0182d0865f3b73a9213ac371f9781a5f2))
- feat: add reusable Tasks and multi-host data analysis workflows ([9e344ea](https://github.com/call518/DeciFlow-AI-Decision/commit/9e344ea703a4615a4090de65a2ea517d9c7fc806))
- feat: add reusable Sources and SSH connection management ([6c9a79e](https://github.com/call518/DeciFlow-AI-Decision/commit/6c9a79e5ea1c66e5b4f2a9b5ed065f8270916021))
- refactor: simplify Action storage and remove revision tracking ([d440e7e](https://github.com/call518/DeciFlow-AI-Decision/commit/d440e7e627e0b469f6b1745e93986ccf41657369))

## [0.3.1](https://github.com/call518/DeciFlow-AI-Decision/compare/0.3.0...0.3.1) - 2026-10-15

- docs: align guides and JSON examples with current behavior ([d715cc2](https://github.com/call518/DeciFlow-AI-Decision/commit/d715cc21519012772baad18f108c0cbf0d0068d7))

## [0.3.0](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.9...0.3.0) - 2026-10-15

- feat: replace Docker launch scripts with Compose ([1bad539](https://github.com/call518/DeciFlow-AI-Decision/commit/1bad539852a0d1be15faa62082582f1fbf1d81b4))
- docs: make CPU the default for Docker quick start ([e9168ab](https://github.com/call518/DeciFlow-AI-Decision/commit/e9168ab2f9727e582aea3b4b1a4aea5b0b8d2631))

## [0.2.9](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.8...0.2.9) - 2026-10-15

- feat: evaluate category, urgency, and ticket need in one request ([ae59eb5](https://github.com/call518/DeciFlow-AI-Decision/commit/ae59eb5e3207a38496ac4a1b99aabe497199d200))

## [0.2.8](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.7...0.2.8) - 2026-10-14

- fix: correct default log directory to /var/log/deciflow ([1b54cfa](https://github.com/call518/DeciFlow-AI-Decision/commit/1b54cfaf9a9601156c343217c16ec6975922be04))
- fix: make classification result metrics responsive ([692096d](https://github.com/call518/DeciFlow-AI-Decision/commit/692096dc7c00fa98b82b7459e1cce823fbc930a7))
- docs: prohibit sensitive and personal data in AGENTS.md ([dc07671](https://github.com/call518/DeciFlow-AI-Decision/commit/dc07671bb7cf1754150d68cb6a9c194d33afae52))
- docs: add release note guidelines to AGENTS.md ([da1c504](https://github.com/call518/DeciFlow-AI-Decision/commit/da1c504f50df428025721b351f45f75630039d14))

## [0.2.7](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.6...0.2.7) - 2026-10-12

- docs: clarify Laya can run on CPU without CUDA ([ca4fd2e](https://github.com/call518/DeciFlow-AI-Decision/commit/ca4fd2e173bfccc86793181f7c0474c74d2fb2d2))
- docs: clarify Laya CPU and CUDA ports in env comments ([b42ce02](https://github.com/call518/DeciFlow-AI-Decision/commit/b42ce02adb9a28f3818f786d9ec36d74609b6118))
- fix: use host port 8001 for the Laya CPU container ([9c6f4f1](https://github.com/call518/DeciFlow-AI-Decision/commit/9c6f4f13ba63856bcbf4309820fbc41a32b68f89))
- fix: distinguish Laya CPU and CUDA container names ([1e69a1f](https://github.com/call518/DeciFlow-AI-Decision/commit/1e69a1f74624e8fccd111b2434c61b0bcf68c155))

## [0.2.6](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.5...0.2.6) - 2026-10-12

- docs: clarify Action environment changes and reset behavior ([6ac2081](https://github.com/call518/DeciFlow-AI-Decision/commit/6ac2081a3cd0e7dba6a3941d4493910d4100e743))

## [0.2.5](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.4...0.2.5) - 2026-10-12

- refactor: unify persistent storage under DECIFLOW\_DATA\_DIR ([32fccda](https://github.com/call518/DeciFlow-AI-Decision/commit/32fccda72b692824da8020fccb0aa0470e2d7b35))

## [0.2.4](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.3...0.2.4) - 2026-10-12

- feat: improve processing metrics and log input controls ([310b55c](https://github.com/call518/DeciFlow-AI-Decision/commit/310b55c0970b48204081cb5cb0e6825cb064070f))

## [0.2.3](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.2...0.2.3) - 2026-10-12

- fix: persist default criteria and clarify profile management ([785a9a5](https://github.com/call518/DeciFlow-AI-Decision/commit/785a9a5469c0090429b390c7622dd5aa6f9235dd))
- feat: add Criteria management and improve configuration navigation ([766b955](https://github.com/call518/DeciFlow-AI-Decision/commit/766b955fb66f57b49c4587d82ee44f1d1b8b72fc))

## [0.2.2](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.1...0.2.2) - 2026-10-12

- feat: add DeciFlow branding to UI and READMEs ([0a8fbb2](https://github.com/call518/DeciFlow-AI-Decision/commit/0a8fbb22becf182d4e8d78b17e3b0921322df93c))

## [0.2.1](https://github.com/call518/DeciFlow-AI-Decision/compare/0.2.0...0.2.1) - 2026-10-12

- docs: streamline READMEs with GPU Docker quick start ([bc9aac8](https://github.com/call518/DeciFlow-AI-Decision/commit/bc9aac885b67263a984272f7ced54862cda1d869))

## [0.2.0](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.9...0.2.0) - 2026-10-12

- fix: disable JSON export until processing ends and results are available ([23e59a0](https://github.com/call518/DeciFlow-AI-Decision/commit/23e59a02b83f487ab3ed1567f3197ed489e1c439))
- docs: remove implementation status and roadmap from READMEs ([586ac88](https://github.com/call518/DeciFlow-AI-Decision/commit/586ac88c58e5b7492d29d8fd47256164807064a0))
- chore: ignore Vim swap files ([f0b732e](https://github.com/call518/DeciFlow-AI-Decision/commit/f0b732ec2f2d2da80aae028f4ca258a4109c747e))

## [0.1.9](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.8...0.1.9) - 2026-10-12

- feat: preserve analysis jobs across browser refreshes ([b553260](https://github.com/call518/DeciFlow-AI-Decision/commit/b553260ac5162aeb548834fc99b1bfa8184d113c))
- deps(deps-dev): bump laya from 0.4.0 to 0.4.1 ([d78cdc5](https://github.com/call518/DeciFlow-AI-Decision/commit/d78cdc538e95624d6dcb981c6c1da84b45b28235))
- chore: allow sample-logs/\*.log while keeping other log files ignored ([ed6f5a2](https://github.com/call518/DeciFlow-AI-Decision/commit/ed6f5a2819bc6021c05981be15feda37210b7961))

## [0.1.8](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.7...0.1.8) - 2026-10-11

- feat: add Python Actions management and simplify log source UI ([64166e7](https://github.com/call518/DeciFlow-AI-Decision/commit/64166e7ff79c854146682d6dc6fa04a2d550542f))

## [0.1.7](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.6...0.1.7) - 2026-10-11

- docs: explain DeciFlow uncertainty and review rules ([fb7594f](https://github.com/call518/DeciFlow-AI-Decision/commit/fb7594f6b0a3394fe2f63277ca51924d359bf05a))

## [0.1.6](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.5...0.1.6) - 2026-10-11

- docs: clarify automatic Laya token budget selection ([b2c222d](https://github.com/call518/DeciFlow-AI-Decision/commit/b2c222dda38d8f37430beef10468e10734ed7610))
- LAYA\_MODEL=english ([5da9264](https://github.com/call518/DeciFlow-AI-Decision/commit/5da9264c58fd4c5b381afcb3d0a55550108a74f2))

## [0.1.5](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.4...0.1.5) - 2026-10-11

- docs: add real classification JSON example and field reference ([518b6bb](https://github.com/call518/DeciFlow-AI-Decision/commit/518b6bb03959f91fd86a57cc62a40c81739c6d70))

## [0.1.4](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.3...0.1.4) - 2026-10-11

- feat: improve chart filters and display selected model ([3072c3f](https://github.com/call518/DeciFlow-AI-Decision/commit/3072c3f44801844e47d95552a10788a3202446d1))

## [0.1.3](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.2...0.1.3) - 2026-10-11

- Update README ([ccd62d6](https://github.com/call518/DeciFlow-AI-Decision/commit/ccd62d601ca1ecefa290cfdf97e397e1de3a4397))
- Update README - Add Architecture ([338eee4](https://github.com/call518/DeciFlow-AI-Decision/commit/338eee4dade8d61fd0b8bd507035c5c14e3b1bea))
- Update default CONCURRENCY to 4 ([8f3c5f2](https://github.com/call518/DeciFlow-AI-Decision/commit/8f3c5f2521535a637051917c7a730c3b248c834c))
- Update README ([84bf782](https://github.com/call518/DeciFlow-AI-Decision/commit/84bf782a754afff8a6724092d02420ffbd7a124f))
- docs: consolidate implementation status and roadmap into a checklist table ([dc089c2](https://github.com/call518/DeciFlow-AI-Decision/commit/dc089c283fecde1c69c3bfd43122494d3a9e6f1f))
- Add DeepWiki ([dd45cd2](https://github.com/call518/DeciFlow-AI-Decision/commit/dd45cd2d5fe0095862ce204dacba65398ce23634))
- deps(deps-dev): bump laya from 0.3.20 to 0.4.0 ([12e3620](https://github.com/call518/DeciFlow-AI-Decision/commit/12e36209ebc11261645f5f1c10accc1fc5033afd))
- Create dependabot.yml ([d55ba2d](https://github.com/call518/DeciFlow-AI-Decision/commit/d55ba2d0238c9812fccf36c1eea89364fed50e60))
- Add pre-commit ([70a84ff](https://github.com/call518/DeciFlow-AI-Decision/commit/70a84ff98430da562b3d18ba79b22c0ef211262e))

## [0.1.2](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.1...0.1.2) - 2026-10-10

- Add LICENSE file ([ab1a332](https://github.com/call518/DeciFlow-AI-Decision/commit/ab1a332a895705f2e95c53a58b7b44b81e182b5a))

## [0.1.1](https://github.com/call518/DeciFlow-AI-Decision/compare/0.1.0...0.1.1) - 2026-10-10

- docs: highlight real-time AI classification and add demo video links ([94bb888](https://github.com/call518/DeciFlow-AI-Decision/commit/94bb8883811ffb35f35925541c40dd93f0cac0d0))
- Update default ONCURRENCY : 1 to 2 ([8188291](https://github.com/call518/DeciFlow-AI-Decision/commit/818829114e8d84c3d481497b1ee6e2fc6be67c1c))
- Update scripts/\*.sh ([3eb3298](https://github.com/call518/DeciFlow-AI-Decision/commit/3eb3298f36c8013f1bea9c9feabe4c50356e920a))

## [0.1.0](https://github.com/call518/DeciFlow-AI-Decision/compare/0.0.9...0.1.0) - 2026-10-10

- feat(ui): add live classification throughput metric ([1a0685f](https://github.com/call518/DeciFlow-AI-Decision/commit/1a0685fb89be2931a4184e1dca967fd0519039cd))
- refactor: unify analysis mode names across UI and API ([4c738d0](https://github.com/call518/DeciFlow-AI-Decision/commit/4c738d0a24c007b2abbe59926a7c0b56c85a60d2))

## [0.0.9](https://github.com/call518/DeciFlow-AI-Decision/compare/0.0.8...0.0.9) - 2026-10-10

- refactor: align analysis mode names with Realtime, Batch, and Paste ([68dd375](https://github.com/call518/DeciFlow-AI-Decision/commit/68dd375a3816b57ff158f81326dafd20c452dbb3))

## [0.0.8](https://github.com/call518/DeciFlow-AI-Decision/compare/0.0.7...0.0.8) - 2026-10-10

- refactor(config): rename trusted CSRF origins setting ([508c374](https://github.com/call518/DeciFlow-AI-Decision/commit/508c3747f4fd6bc98dea62e2e876c731e43c4e72))

## [0.0.7](https://github.com/call518/DeciFlow-AI-Decision/compare/0.0.6...0.0.7) - 2026-10-10

- refactor(docker): run DeciFlow from a mounted Git checkout ([5660e30](https://github.com/call518/DeciFlow-AI-Decision/commit/5660e303e16a28262675206f6f7be34f7f41d945))

## [0.0.6](https://github.com/call518/DeciFlow-AI-Decision/compare/0.0.5...0.0.6) - 2026-10-10

- feat(ui): add inline JSON copy and improve action styling ([fcd1698](https://github.com/call518/DeciFlow-AI-Decision/commit/fcd16981de5bfac9fb0ba9cc5c1413ca0c086026))
- fix: improve classification consistency and uncertainty reporting ([00b592b](https://github.com/call518/DeciFlow-AI-Decision/commit/00b592b7921db5f3c83376fb8b6ebb2929bb3385))
- feat: improve classification result inspection and update controls ([9024362](https://github.com/call518/DeciFlow-AI-Decision/commit/90243621ac6d3c98067b2fa447ae33dd77f9e6c2))

## [0.0.5](https://github.com/call518/DeciFlow-AI-Decision/compare/0.0.4...0.0.5) - 2026-10-10

- feat: display log source host information in sidebar ([c67c4cf](https://github.com/call518/DeciFlow-AI-Decision/commit/c67c4cf3998e424445a3e3cdc27e28c24641926a))

## [0.0.4](https://github.com/call518/DeciFlow-AI-Decision/compare/0.0.3...0.0.4) - 2026-10-10

- feat: configure engine concurrency and improve realtime monitoring ([15617bc](https://github.com/call518/DeciFlow-AI-Decision/commit/15617bc0072fd7423c89364479caa07ce12e9e9e))

## [0.0.3](https://github.com/call518/DeciFlow-AI-Decision/compare/0.0.2...0.0.3) - 2026-10-10

- feat: add total processing time and improve metrics layout ([e2138e2](https://github.com/call518/DeciFlow-AI-Decision/commit/e2138e262f1c309034b59fa0138b4bf159f54a18))
- feat: rename analysis modes to Paste, Batch, and Realtime ([53a2fc6](https://github.com/call518/DeciFlow-AI-Decision/commit/53a2fc62aa9d0720aeebbac6f997f54ad904c9df))

## [0.0.2](https://github.com/call518/DeciFlow-AI-Decision/compare/0.0.1...0.0.2) - 2026-10-10

- feat: add three-way review filter to classification results ([bfc6035](https://github.com/call518/DeciFlow-AI-Decision/commit/bfc6035396525684ad2f17c1221991d470ba4418))

## [0.0.1](https://github.com/call518/DeciFlow-AI-Decision/commits/0.0.1) - 2026-10-10

- feat: expand DeciFlow log classification and remote Laya support ([187a907](https://github.com/call518/DeciFlow-AI-Decision/commit/187a9076dbfd3b25386b2580206a2361df13245d))
- feat: expand DeciFlow log classification and remote Laya support ([ba36c42](https://github.com/call518/DeciFlow-AI-Decision/commit/ba36c424ca0c756fa85bf9660336c16abbff01a3))
- Initial commit ([4ffda44](https://github.com/call518/DeciFlow-AI-Decision/commit/4ffda44fd86ec01a4933a9b0af13209591aeacdf))
