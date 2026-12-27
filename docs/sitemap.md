# BLUESPHERE IT: business summary and sitemap

Scope: design-only revamp. Page copy stays exactly as supplied. No design decisions are made here.

## 1. The business

| | |
|---|---|
| **What it is** | Australian managed IT services provider (MSP), B2B |
| **Domain** | IT support, cybersecurity, Microsoft cloud, networks, continuity, consulting |
| **Audience** | Small and medium businesses, professional services, growing organisations without a large internal IT team |
| **Where** | Melbourne (VIC) and Perth (WA), plus remote delivery elsewhere in Australia, subject to service requirements |
| **Technology focus** | Microsoft: 365, Azure, Entra ID, Intune, Defender, Configuration Manager |
| **Differentiator** | MIP: reviewing licences, subscriptions, suppliers and usage to improve value |
| **Positioning** | "Your technology partner, not just another IT provider." |
| **Tone** | Practical, plain, measured; avoids guarantees |
| **Conversion goal** | One: an enquiry through `/contact-us/` |

## 2. Sitemap

URLs stay flat, as in the existing links.

```
Home  /
├── Services  /services/
│   ├── 01 Managed IT Services                    /managed-it-services/
│   ├── 02 Cybersecurity                          /cybersecurity/
│   ├── 03 Cloud Solutions                        /cloud-solutions/
│   ├── 04 Network Management & Maintenance       /network-management-maintenance/  (URL to confirm)
│   ├── 05 Business Continuity & Disaster Recovery /business-continuity/
│   ├── 06 IT Consulting                          /it-consulting/
│   └── 07 Managed Intelligence Provider (MIP)    /managed-intelligence-provider/
├── About Us  /about-us/
└── Contact Us  /contact-us/
```

Supporting pages with no copy supplied: Privacy Policy, 404, form confirmation.

### Navigation

- **Header:** Home, Services (dropdown of 7, parent links to `/services/`), About Us, and Contact Us as the button.
- **Footer:** all 7 services, About Us, Contact Us, Melbourne and Perth, Privacy Policy once supplied.

### Main journeys

1. Knows the need: Home → service page → Contact
2. Comparing options: Home → Services → service page → Contact
3. Checking credibility: Home → About Us → Contact
4. Arrives from search: service page → Contact, or another service through the menu

## 3. Pages and sections

Copy for each page is in `content/`; the original HTML is in `source-html/`.

| Page | Copy | Sections, in order |
|---|---|---|
| Home | `home.md` | Hero · 7 services · Why BLUESPHERE IT · Who we support · Locations · How we work (3 steps) · CTA |
| Services | `services.md` | Hero · 7 services with lists · Connected approach · Who we work with · Locations · CTA |
| About Us | `about-us.md` | Hero · Who we are · Mission · 7 services · 6 values · Approach (3 steps) · Locations · CTA |
| Contact Us | `contact-us.md` | Hero · Contact details and form · 7 service areas · CTA |
| 7 service pages | see below | Hero · Introduction and panel · 6 capabilities · Approach and panel · Who we support · Locations · CTA |

| Service page | Copy | Differences from the shared structure |
|---|---|---|
| Managed IT Services | `managed-it-services.md` | Extra section after capabilities: "Beyond everyday IT support" (4 cards) |
| Cybersecurity | `cybersecurity.md` | None |
| Cloud Solutions | `cloud-solutions.md` | None |
| Network Management | `network-management.md` | None |
| Business Continuity | `business-continuity.md` | None |
| IT Consulting | `it-consulting.md` | Extra section after Who we support: "Connected IT services" (3 linked cards) |
| MIP | `managed-intelligence-provider.md` | 5 points per capability, not 8, and no business outcome |

The 11 pages therefore need five templates: Home, Services, About Us, Contact Us and one shared service page.

## 4. To resolve

**Needed from the business**

1. **Network page URL.** Home and Services link to `/network-infrastructure/`; About Us links to `/network-management-maintenance/`. Choose one and redirect the other.
2. **Contact email.** The page still reads "Replace this with your business email address".
3. **Contact form.** Still a placeholder. Needs a destination address and confirmation message.
4. **Contact location.** Lists Melbourne only, while the rest of the site says Melbourne and Perth. Confirm whether that is intentional.
5. **Privacy Policy.** None supplied, and the form will collect personal details.

**Link changes to approve (no copy changes)**

6. Home's "Explore Our Services" button goes to `/managed-it-services/`; it should go to `/services/`. No supplied page links to `/services/`.
7. The 7 service cards on Contact Us have no links.

**Worth knowing**

8. "Managed Intelligence Provider" is also used in the IT industry for AI-focused services. Here it means cost and value review, so the design should make that clear early.
9. The supplied copy has no testimonials, case studies, certifications, team details or phone number.
10. The live site was not reviewed. Its header, footer, menu, images and any extra pages still need checking against this sitemap.
