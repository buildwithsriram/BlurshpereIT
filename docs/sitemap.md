# BLUESPHERE IT: business summary and sitemap

Scope: design-only revamp. Page copy stays exactly as supplied. See `README.md` for building and publishing.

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
│   ├── 04 Network Management & Maintenance       /network-management-maintenance/  (old /network-infrastructure/ redirects here)
│   ├── 05 Business Continuity & Disaster Recovery /business-continuity/
│   ├── 06 IT Consulting                          /it-consulting/
│   └── 07 Managed Intelligence Provider (MIP)    /managed-intelligence-provider/
├── About Us  /about-us/
└── Contact Us  /contact-us/
```

Supporting pages: 404 and form confirmation (short functional wording). Privacy Policy and Terms appear once their text is supplied.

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

## 4. Status

**Needed from the business**

1. **Contact email**, both to show on the page and to receive enquiries. The supplied page still reads "Replace this with your business email address".
2. **Privacy Policy and Terms.** None supplied, and the form collects personal details.
3. **Contact location.** The Contact copy lists Melbourne only, while the rest of the site says Melbourne and Perth. Kept as supplied.
4. **Original logo file.** The current one was taken from a screen recording of the existing site.
5. **Final web address**, for the sitemap, canonical links and share previews.

**Link changes made (no copy changes)**

6. The network page is `/network-management-maintenance/`; `/network-infrastructure/` redirects to it.
7. Home's "Explore Our Services" goes to `/services/` (it pointed to `/managed-it-services/`).
8. The 7 service areas on Contact Us link to their pages.

**Added wording (not supplied by the business)**

9. Form labels, form messages, the 404 page and the enquiry-sent page.

**Worth knowing**

10. "Managed Intelligence Provider" is also used in the IT industry for AI-focused services. Here it means cost and value review.
11. The supplied copy has no testimonials, case studies, certifications, team details or phone number, so none appear.
