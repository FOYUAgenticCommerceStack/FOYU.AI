# Changelog

Every notable change to foyu.ai, the FOYU website and developer docs, newest first. Entries come from merged pull requests; each links to its pull request for the detail.

The site deploys continuously from `main`, so this log is grouped by week rather than by version.


## Week of 28 Dec 2026

- Docs: Foundry is in the header next to Magister, Pay, Bridge and Trust, on every docs page. Headings no longer show a ¶ link; the docs build fails if one comes back.

## Week of 21 Dec 2026

- Repository: the page snapshots search engines read are checked on the pull request that changes a page, instead of by a job that could never save them; CI fails when a page of the repository names a file or repository that does not exist.
- API reference: the order route shows its recorded answers (placed, needs approval, processing, with the store), and so does sign-in.
- Docs for agents: five onboarding pages (merchants, partners, scripts and CI, outside assistants, store agents), each ending with a first call that works; every docs page as Markdown next to the page; `llms.txt` lists them all; the Platform API reference shows recorded answers and who can call each route; the Claude Code plugin is on the MCP page.
- Docs: a Foundry page at /docs/foundry; Magister, Pay, Bridge and Trust docs rebuilt for their December releases (order file, shared plans, proof of who an outside agent is).

## Week of 14 Dec 2026

- Freeze sweep: GitHub Actions updated (checkout 7, setup-node 7, upload-artifact 7); README screens from the live site.
- Repo shell: agent, testing and release guides, bots, pinned actions, Buzz-layout README ([#68](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/68))
- Docs: Magister docs site at /docs/magister ([#67](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/67))
- Docs: logo goes to the business home instead of reloading /docs ([#66](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/66))
- Gradient logo from first paint; logo links to the business home you spent most time on ([#65](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/65))
- Add product pages, Solutions pages and a cleaner Solutions menu ([#64](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/64))

## Week of 7 Dec 2026

- Put the gradient logo back on business pages ([#63](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/63))
- Move business pages under /business ([#62](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/62))
- Guides hub at /guides ([#61](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/61))
- New business menus, three guides, Contact sales and the Docs home ([#60](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/60))
- Remove the /learn pages and /about ([#59](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/59))
- Answer pages, comparison and About for AI search; faster mobile film; API catalog ([#58](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/58))
- Partners title without named sectors; fix per-page meta descriptions ([#57](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/57))
- Page titles: FOYU | ... instead of FOYU: ... ([#56](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/56))
- Search Console verification, sitelinks footer, /docs without redirect ([#55](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/55))
- Point developers and agents to the new public repos ([#54](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/54))
- Serve persona pages without a redirect ([#53](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/53))
- Make foyu.ai readable by search engines and AI agents ([#52](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/52))
- Remove the demo/devices page ([#51](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/51))
- Bring the repository to A2A-level presentation ([#50](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/50))
- Demo store: FOYU Demo Devices page and site proof for the public demo ([#49](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/49))
- Proxy foyu.ai/merchants/store-agent to the web app (Store Agent insta ([#47](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/47))

## Week of 30 Nov 2026

- Join Now: email code step for sign-in ([#46](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/46))
- Landing: fix sideways scroll on phones and hidden carousel buttons on desktop ([#45](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/45))
- Privacy and Terms follow the phone's dark mode ([#44](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/44))

## Week of 23 Nov 2026

- Proxy /mini/ and /a2a/ to the PoC (agentic Mini-Store storefronts and agents) ([#43](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/43))
- Site checks: links, redirects, headers, secrets and a weekly live check ([#42](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/42))
- Partners: Join Now opens the Mini-Program for invited emails ([#41](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/41))
- Restore the Harbour gradient wordmark on non-consumer pages ([#40](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/40))
- Solid wordmark below 120px ([#39](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/39))
- Lowercase forwarding and a branded 404 page ([#38](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/38))
- Fix blank merchant mockups; business URL structure for every landing page ([#37](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/37))
- Docs: Instrument Sans for every word ([#36](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/36))
- Docs rebuilt as one docs site in the business-page theme ([#35](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/35))
- MCP setup page, FOYU API page, consumer link, forward the business MCP servers ([#34](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/34))
- Let the FOYU iPhone app use foyu.ai passkeys ([#33](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/33))
- Proxy foyu.ai/mcp to the FOYU MCP server ([#32](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/32))
- Serve FOYU's OAuth metadata for assistants (MCP) from foyu.ai ([#31](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/31))
- Developers' Join form: save the sign-up and open the app for invited emails ([#30](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/30))
- Join Now with an invited email opens the app directly ([#29](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/29))
- Section web addresses: foyu.ai/joinnow, /merchants/joinnow and more ([#28](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/28))
- Thank-you card: "Already invited? Sign in" instead of the app button ([#27](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/27))
- Link foyu.ai to the PoC surfaces and save Join Now sign-ups ([#26](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/26))

## Week of 16 Nov 2026

- Gallery: show Pip round 4 to browsers that cached the old files ([#25](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/25))
- Gallery: remove dead WebM film links ([#24](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/24))
- Gallery: latest Pip only, and fix broken images ([#23](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/23))
- Consumer eyebrow: Agentic Shopping for Everyone ([#22](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/22))
- Footers match the header, Muse-style legal bar, and Privacy, Cookie and Terms pages ([#21](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/21))
- Gallery: Pip mascot assets ([#20](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/20))
- Umbrella cards link to each page's build section ([#19](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/19))
- Products menu: compact umbrella cards, Agentic Dev Platform, matching Get started links ([#18](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/18))
- Products menu: Mini-Store and Mini-Program as umbrellas; new Partners eyebrow ([#16](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/16))
- Installed app by persona ([#15](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/15))
- Agent icon: smiling mouth ([#14](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/14))
- Mobile business menu: centre the Join Now button ([#13](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/13))
- Mobile business menu: one line above Join Now ([#12](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/12))
- Palette fixed by persona ([#11](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/11))
- Favicons: version tag to bust browser cache ([#10](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/10))
- Favicons: larger wordmark inside the square ([#9](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/9))
- Shorter merchant and partner tab titles ([#8](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/8))
- Merchant and partner tab titles ([#7](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/7))
- Consumer tab title: Your Trusted Shopping Agent ([#6](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/6))
- Per-page browser tab titles ([#5](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/5))
- Business menus: remove consumer links ([#4](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/4))
- Consumer header: Use cases menu and For business ([#3](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/3))
- Give each persona its own web address ([#2](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/2))
- Trim the prototype bar to the Plum/Harbour switch ([#1](https://github.com/FOYUAgenticCommerceStack/foyu.ai/pull/1))
