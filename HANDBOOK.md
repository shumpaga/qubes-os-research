# Qubes OS handbook

Everything we have learned so far about Qubes OS, in one place: a decision briefing, how the system works, an installation runbook, and the topics still to study.

| | |
|---|---|
| **Purpose** | Help the team decide whether to move to Qubes OS, and how to try it safely |
| **Status** | Foundations done: briefing, concepts, installation. Daily use is still to study ([Part IV](#part-iv-daily-use-to-study-next)). |
| **Covers** | Qubes OS 4.3, installer image 4.3.2 |
| **Based on** | The official docs (source commit `a3a30a8`, 2026-11-10), the Qubes security pack (commit `61a418d`, 2026-12-07) and the website's download data (commit `f8abb90`) |
| **Last checked** | 2026-12-09 |
| **Reading time** | Part I: about 14 min · Parts I to IV: about 55 min |

## Contents

| | Part | What you get | Reading time |
|---|---|---|---|
| 🧭 | [**I. Decision briefing**](#part-i-decision-briefing) | What Qubes is, what it protects and what it doesn't, its security record, its costs, and our proposal | 14 min |
| 🧱 | [**II. How Qubes works**](#part-ii-how-qubes-works) | The concepts to know before touching it: qube types, templates, networking, moving data, trust | 11 min |
| 🛠️ | [**III. Installation runbook**](#part-iii-installation-runbook) | Step by step from choosing hardware to the first update, with a check at each step | 22 min |
| 🚧 | [**IV. Daily use (to study next)**](#part-iv-daily-use-to-study-next) | Placeholders: what we know, what to find out, what to read | 8 min |
| 📚 | [**V. Reference**](#part-v-reference) | Troubleshooting, doc errors, glossary, study coverage, fact-check log, sources | for lookup |

## How to read this

**Short on time?** Read [Part I](#part-i-decision-briefing). **Installing?** Read [3.2](#32-hardware) and [3.3](#33-installation-threat-model) first, then follow Part III in order and tick off [3.12](#312-installation-checklist). **Stuck?** Go to [Part V](#part-v-reference).

| Marker | Meaning |
|---|---|
| 💭 **Analysis** | Our own reasoning or proposal. Everything else comes from the official docs or the Qubes security pack, with sources at the end of each section. |
| ⚠️ | The docs look outdated or inconsistent here. Details in [5.2](#52-known-doc-inconsistencies). |
| ✅ 🟡 ⬜ | Studied · partly studied · not studied yet |
| ▸ **Bold line** | Click it to expand details you can skip on a first read |

Coloured boxes: **Note** gives background, **Tip** is our recommendation, **Important** is needed to succeed, **Warning** means risk of losing data or locking yourself out, and **Caution** means a security risk.

---

## Part I: Decision briefing

[TL;DR](#11-tldr) · [What it is](#12-what-qubes-os-is) · [What it protects](#13-what-it-protects-you-from) · [What it doesn't](#14-what-it-does-not-protect-you-from) · [Security record](#15-security-record) · [Costs](#16-what-it-costs) · [Alternatives](#17-how-it-compares) · [Fit](#18-who-it-fits) · [Proposal](#19-proposal-a-time-boxed-pilot) · [Questions](#110-questions-for-the-team)

### 1.1 TL;DR

- **What it is.** A free, open-source desktop operating system that splits one computer into isolated virtual machines called *qubes*: one for work, one for personal use, one for risky browsing, and so on. Windows from all of them share one desktop, each framed in its qube's colour. It runs on the Xen hypervisor.
- **What it buys us.** Containment. If a website, an email attachment or a USB device compromises one qube, the design keeps the others safe. Network cards and USB controllers are isolated in their own qubes, and risky files can be opened in throwaway *disposable* qubes.
- **What it doesn't.** It does nothing for apps inside the same qube. It can't fix compromised hardware or firmware. If the admin qube (dom0) or the hypervisor falls, everything falls. It offers no special privacy outside its Whonix (Tor) qubes.
- **What it costs.** Compatible hardware: VT-x and VT-d, 16 GB of RAM and a fast SSD are recommended, and Intel is preferred. Slower disk access, no GPU acceleration, new habits, and steady maintenance: updates, frequent restarts, template and release upgrades. Help comes from the community, not from a paid service.
- **Security record.** 128 security bulletins since 2011. All 30 bulletins from 2024 to 2026 told users to keep updating normally, and nearly all required a restart. About a third were CPU flaws, a third were in Xen, and a third in Qubes' own code, including the clipboard and the coloured window frames in December 2026.
- **💭 Proposal.** Don't migrate yet. Study the daily-use topics, then run a four-week pilot on one or two spare, compatible computers with clear success criteria ([1.9](#19-proposal-a-time-boxed-pilot)). Decide after the pilot.

### 1.2 What Qubes OS is

> "You can think of using Qubes OS as having many different computers on your desk for different activities but with the convenience of a single physical machine, a single unified desktop environment, and a set of tools for using qubes together securely as parts of a unified system."
> — Qubes FAQ

The approach is called **security by compartmentalization**. The project assumes that all software has bugs and that attackers *will* exploit them. Rather than trying to prevent every exploit, Qubes contains the damage: valuable data stays away from risky activities, so one successful attack can't take down everything at once.

| | |
|---|---|
| **Current release** | Qubes OS 4.3, supported since 2025-12-21, end date not set. The installer image is 4.3.2. |
| **Foundation** | Xen 4.19, a "bare-metal" (type 1) hypervisor. The admin qube, dom0, runs Fedora 41. |
| **Systems inside qubes** | Fedora (43, 44) and Debian (13) templates are officially supported. Whonix templates are supported by the Whonix Project. Windows qubes are possible. |
| **History** | The original architecture document dates from 2009; the first release came out on 2012-09-03. |
| **Licence** | Free of charge. The project's own code is free and open source. It ships some non-free firmware, such as CPU microcode, because security fixes need it. |
| **Users** | The FAQ speaks of "tens of thousands" of users. The project estimates them from the unique IPv4 addresses that reach its update servers each month. |
| **Model** | One user per computer. Qubes is not a multi-user system. |
| **Desktop** | Xfce by default; KDE, i3 and AwesomeWM are supported. |

<sub>📄 **Sources:** [Introduction](https://doc.qubes-os.org/en/latest/introduction/intro.html) · FAQ: [what is Qubes OS](https://doc.qubes-os.org/en/latest/introduction/faq.html#what-is-qubes-os), [free and open source](https://doc.qubes-os.org/en/latest/introduction/faq.html#is-qubes-os-free-and-open-source-software), [multi-user](https://doc.qubes-os.org/en/latest/introduction/faq.html#is-qubes-a-multi-user-system), ["tens of thousands"](https://doc.qubes-os.org/en/latest/introduction/faq.html#could-you-please-make-my-preference-the-default) · [Supported releases](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/supported-releases.html) · [R4.3 release notes](https://doc.qubes-os.org/en/latest/developer/releases/4_3/release-notes.html) · [Architecture](https://doc.qubes-os.org/en/latest/developer/system/architecture.html) · [Statistics](https://doc.qubes-os.org/en/latest/introduction/statistics.html#how-is-the-userbase-estimated) · [Getting started: user interface](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#user-interface)</sub>

### 1.3 What it protects you from

| Threat | How Qubes handles it |
|---|---|
| A malicious website or a browser exploit | Only the qube running that browser is affected. The other qubes, its template, and other qubes based on that template stay safe. |
| A malicious email attachment | Open it in a *disposable*: a throwaway qube that is destroyed when you close it. |
| Attacks on Wi-Fi or Ethernet drivers and the network stack | Network cards sit in **sys-net**, an unprivileged qube, fenced off with the IOMMU. dom0 has no networking at all. A compromised net qube can't attack offline qubes, or qubes that use a different net qube. |
| Malicious USB devices | USB controllers sit in **sys-usb**. A device posing as a mouse does nothing until you accept it in dom0, unless you turned on auto-accept. |
| A password copied between qubes leaking to all of them | The global clipboard hands text to the one qube you choose, then wipes itself. |
| One qube faking another's window, such as a fake password prompt | Each window's frame is drawn in its qube's colour. The docs call the frames "unforgeable", but see [1.5](#15-security-record). |
| Theft of a powered-off laptop | Everything except `/boot` is encrypted with LUKS. |
| Theft of private keys from an email client | Split GPG keeps the keys in a separate, network-isolated qube. |
| Exposing your browser to the USB stack to use a security key | The CTAP proxy lets you use two-factor authentication devices without exposing your browser to the full USB stack. |
| Tampering with the boot code by someone with physical access (an "evil maid") | Optional **Anti Evil Maid**, which needs a TPM 1.2 and Intel TXT ([3.10](#310-boot-security-in-depth)) |

<sub>📄 **Sources:** [Getting started](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#the-basics) · FAQ: [how Qubes provides security](https://doc.qubes-os.org/en/latest/introduction/faq.html#how-does-qubes-os-provide-security), [disk encryption](https://doc.qubes-os.org/en/latest/introduction/faq.html#does-qubes-use-full-disk-encryption-fde) · [Security-critical code: networking](https://doc.qubes-os.org/en/latest/developer/system/security-critical-code.html#attacks-on-networking-components) · [Installation guide: Initial Setup](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#initial-setup) · [Copy and paste text](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-copy-and-paste-text.html#security) · [Split GPG](https://doc.qubes-os.org/en/latest/user/security-in-qubes/split-gpg.html) · [Introduction: features](https://doc.qubes-os.org/en/latest/introduction/intro.html#features) · [Anti Evil Maid](https://doc.qubes-os.org/en/latest/user/security-in-qubes/anti-evil-maid.html)</sub>

### 1.4 What it does not protect you from

> [!CAUTION]
> These limits come from the docs themselves. Most real-world mistakes with Qubes happen here, so everyone on the team should know them.

1. **Attacks inside one qube.** In the docs' words, Qubes "does not attempt to provide any security isolation for applications running within the same domain." A compromised browser in the *work* qube can reach everything else in *work*. The protection depends on how well we split activities into qubes.
2. **Compromised hardware or firmware.** "No operating system, not even Qubes, can help you if you're installing it on hardware that is already compromised." That includes the CPU, GPU, disks, motherboard, BIOS/UEFI and other firmware, and supply-chain attacks can be undetectable.
3. **A compromised dom0 or hypervisor.** If dom0 is compromised, "it would be 'game over'". Someone who breaks out of the hypervisor could control the whole system; the FAQ calls that "very unlikely". The project trusts Xen and some dom0 components "more or less 'blindly'", because it can't audit them fully.
4. **Malicious software you choose to run.** Isolation contains bugs; it doesn't make backdoored software safe. "We must trust at least some of the vendors that supply the code we run", which in practice means Fedora.
5. **Data moved in the wrong direction.** Text or files copied from a less trusted qube into a more trusted one can carry an exploit. The docs' rule is to copy only from more trusted to less trusted qubes.
6. **Privacy outside Whonix.** "Qubes OS does not claim to provide special privacy (as opposed to security) properties in non-Whonix qubes. This includes disposables."
7. **Human error.** Colours are labels you choose; "the system itself does not treat the colors differently". Nothing stops you from logging in to your bank in the *untrusted* qube.
8. **Focus stealing.** A malicious qube could open a window just before you paste, and receive the text. The docs suggest a window-manager setting but haven't confirmed that it is enough.
9. **Several users on one computer** and **UEFI Secure Boot**: neither is supported.

> 💭 **Analysis.** Qubes changes the question from "is this computer infected?" to "which compartment is infected, and what was in it?". Its value depends on two habits: splitting work into qubes well, and moving data only from more trusted to less trusted qubes.

<sub>📄 **Sources:** [Security design goals](https://doc.qubes-os.org/en/latest/developer/system/security-design-goals.html) · [Installation security](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/install-security.html) · [Getting started](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#the-basics) · Security-critical code: [third-party components](https://doc.qubes-os.org/en/latest/developer/system/security-critical-code.html#security-critical-third-party-components), [buggy vs. backdoored code](https://doc.qubes-os.org/en/latest/developer/system/security-critical-code.html#buggy-code-vs-backdoored-code) · FAQ: [separate physical machine](https://doc.qubes-os.org/en/latest/introduction/faq.html#how-does-qubes-os-compare-to-using-a-separate-physical-machine), [privacy outside Whonix](https://doc.qubes-os.org/en/latest/introduction/faq.html#what-about-privacy-in-non-whonix-qubes), [Secure Boot](https://doc.qubes-os.org/en/latest/introduction/faq.html#is-secure-boot-supported) · Copy and paste text: [security](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-copy-and-paste-text.html#security), [focus stealing](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-copy-and-paste-text.html#focus-stealing) · [Getting started: colour and security](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#color-security)</sub>

### 1.5 Security record

When a vulnerability affects Qubes, its security team publishes a signed **Qubes Security Bulletin (QSB)** in the Qubes security pack and announces it on the qubes-announce mailing list. We counted the bulletins in the security pack (commit `61a418d`, 2026-12-07): **128 since 2011**.

<details>
<summary><b>Bulletins per year</b></summary>

| Year | Bulletins | |
|---|---:|---|
| 2011 | 1 | █ |
| 2012 | 4 | ████ |
| 2013 | 3 | ███ |
| 2014 | 4 | ████ |
| 2015 | 11 | ███████████ |
| 2016 | 5 | █████ |
| 2017 | 8 | ████████ |
| 2018 | 9 | █████████ |
| 2019 | 11 | ███████████ |
| 2020 | 7 | ███████ |
| 2021 | 11 | ███████████ |
| 2022 | 13 | █████████████ |
| 2023 | 11 | ███████████ |
| 2024 | 8 | ████████ |
| 2025 | 3 | ███ |
| 2026 | 19 | ███████████████████ |

2026 counts bulletins up to QSB-128 (2026-12-05).

</details>

**The last 30 bulletins** (QSB-099 to QSB-128, January 2024 to December 2026), grouped by where the flaw was:

| Where the flaw was | Bulletins | Examples (title, year) |
|---|---:|---|
| CPU hardware or microcode | 10 | Register File Data Sampling (2024) · Multiple CPU branch prediction vulnerabilities (2025) · AMD CPU Opcode Cache corruption (2026) · Intel CPU firmware vulnerabilities (2026) |
| Xen hypervisor and its tools | 9 | Double unlock in x86 guest IRQ handling (2024) · Use after free of paging structures in EPT (2026) · Arbitrary read/write via grant copy (2026) |
| Qubes' own code | 9 | Qrexec policy leak via policy.RegisterArgument service (2024) · Dom0 arbitrary code execution in qvm-copy-to-vm error reporting (2026) · Global clipboard injection (2026) · Colored frame bypass on certain windows (2026) |
| Other software that Qubes ships | 2 | xfce4-screensaver login bypass (2026) · Package verification bypass in APT (2026) |

<sub>The grouping is ours, made from the bulletin titles; some titles are shortened.</sub>

**What users had to do:**

- All 30 tell you to keep updating normally, with the Qubes Update tool or its command-line equivalents.
- One of them (QSB-122, about APT) adds a required order for people who update from the command line: dom0 first, then the templates. It also says never to update a qube with `apt` directly, "as this bypasses built-in Qubes OS update security measures."
- 27 of the 30 require a restart afterwards: of dom0 (that is, the whole computer), of the affected qubes, or of the user session. Two of them, QSB-127 and QSB-128, drop a word ("you must all running qubes") but plainly mean a restart. QSB-122 recommends one; only QSB-099 and QSB-118 mention none.
- Not every fix arrived at once. When QSB-108 came out (2025), Qubes shipped AMD's microcode fix for non-server CPUs, but AMD hadn't released one for server CPUs yet. Their owners had to wait, or look for a firmware update from the motherboard maker.

**Canaries.** The security team also publishes signed statements called *canaries*. The latest, canary 049 (2026-12-03), states that "No warrants have ever been served to us with regard to the Qubes OS Project", repeats the master signing key's fingerprint, and announces the next canary for the first fourteen days of March 2027. We checked both of its signatures ([5.5](#55-fact-check-log)).

> 💭 **Analysis.**
> - **Hardware matters.** About a third of recent bulletins are CPU flaws. Intel CPUs get microcode fixes through normal Qubes updates. The docs say AMD laptops and desktops typically get them only through firmware updates from the computer maker ([3.2](#32-hardware)); QSB-108 was an exception.
> - **The safety features have bugs too.** In 2026 alone, bulletins fixed flaws in the clipboard, the coloured frames, file copying, split-gpg2 and the CTAP proxy. Read "unforgeable" and "secure" in the docs as design goals that get fixed when broken, not as guarantees.
> - **The fix is nearly always the same:** update, then restart. Plan for frequent restarts.
> - **2026 had the most bulletins of any year** (19), after only 3 in 2025. The bulletins don't say why, and this data can't tell more bugs from more scrutiny.

<sub>📄 **Sources:** the `QSBs/` and `canaries/` folders of [qubes-secpack](https://github.com/QubesOS/qubes-secpack) · [Qubes security pack](https://doc.qubes-os.org/en/latest/project-security/security-pack.html) · [Support: qubes-announce](https://doc.qubes-os.org/en/latest/introduction/support.html#qubes-announce)</sub>

### 1.6 What it costs

| Area | Cost |
|---|---|
| 💻&nbsp;**Hardware** | A 64-bit Intel or AMD CPU with VT-x/AMD-V, EPT/RVI and VT-d/AMD-Vi. 6 GB of RAM minimum, 16 GB recommended. 32 GB of disk minimum, 128 GB on a fast SSD recommended. Intel integrated graphics are strongly recommended; Nvidia may need a lot of troubleshooting. Meeting the requirements doesn't guarantee that Qubes runs ([3.2](#32-hardware)). |
| 🐢&nbsp;**Performance** | Several qubes start at boot and share the machine. Reading from disk is slower because of the virtualization. The FAQ's advice is more powerful hardware: a fast CPU, a lot of memory and fast SSDs. |
| 🎮&nbsp;**Graphics** | No GPU acceleration: qubes render graphics on the CPU. Giving a qube its own GPU is possible but "currently not recommended": it takes significant effort, a second GPU and security trade-offs. The FAQ suggests a separate device for GPU-heavy work. |
| 🎓&nbsp;**Learning&nbsp;curve** | "Prior experience with Linux can be helpful." New habits: install software in templates, copy text with two extra shortcuts, move files with "Copy to Other AppVM…", decide which qube each task belongs in. |
| 🔧&nbsp;**Maintenance** | Update dom0 and every template, and restart often ([1.5](#15-security-record)). Move templates to new Fedora and Debian releases as old ones reach end of life. Upgrade Qubes itself within six months of each new release ([2.10](#210-releases-and-support)). |
| 🤝&nbsp;**Support** | A forum and mailing lists. The docs say plainly: "They are *not* your personal, paid support service. **No one owes you a reply.**" We found no mention of paid support in the docs. |
| 💶&nbsp;**Money** | The OS is free. Certified computers are sold with Qubes preinstalled. |
| 🚫&nbsp;**Not&nbsp;supported** | Several users on one computer. UEFI Secure Boot. Installing Qubes inside a virtual machine: some users manage it, but it's "neither recommended nor supported", so plan the pilot on real hardware. |

> 💭 **Analysis.** Recent releases came about two years apart (4.1 in February 2022, 4.2 in December 2023, 4.3 in December 2025). Expect a full release upgrade every two years or so, with a six-month window each time, on top of the template upgrades.

<sub>📄 **Sources:** [System requirements](https://doc.qubes-os.org/en/latest/user/hardware/system-requirements.html) · FAQ: [slowness](https://doc.qubes-os.org/en/latest/introduction/faq.html#why-is-qubes-so-slow-and-how-can-i-make-it-faster), [hardware acceleration](https://doc.qubes-os.org/en/latest/introduction/faq.html#can-i-run-applications-like-games-and-video-editors-which-require-hardware-acceleration), [virtual machines](https://doc.qubes-os.org/en/latest/introduction/faq.html#can-i-install-qubes-in-a-virtual-machine-e-g-on-vmware) · [Introduction](https://doc.qubes-os.org/en/latest/introduction/intro.html#features) · [Support: discussion guidelines](https://doc.qubes-os.org/en/latest/introduction/support.html#discussion-guidelines) · [Supported releases](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/supported-releases.html) · [Certified hardware](https://doc.qubes-os.org/en/latest/user/hardware/certified-hardware/certified-hardware.html)</sub>

### 1.7 How it compares

> [!NOTE]
> This comparison is the Qubes project's own, from its FAQ.

| Approach | How it separates things | Weak point, according to the FAQ |
|---|---|---|
| A conventional OS with antivirus and firewall | Detecting known threats | Detection-based, so it can't stop new ("zero-day") attacks |
| A live system booted for sensitive work, such as Tails | A fresh session at each boot | "Monolithic": all software runs in the same OS, so one compromise exposes the whole session |
| Virtual machines on a normal OS (VirtualBox, VMware Workstation) | A "type 2" hypervisor that runs inside the host OS | "Only as secure as the host OS itself" |
| Separate physical computers | Physical separation (an air gap) | Cumbersome and expensive; no secure way to move data between them; each machine is still monolithic; malware that bridges air gaps exists. *Strengths:* no hypervisor to break, and it pairs naturally with physical security. |
| **Qubes OS** | A "type 1" hypervisor, Xen, on bare metal | Someone who breaks out of Xen controls everything; the FAQ calls this very unlikely |

> 💭 **Analysis.** Live systems such as Tails pursue other goals, such as leaving no trace, so that row isn't a like-for-like comparison. For us, the row that matters is the third: VMs on our current OS cost little, but they are only as safe as that OS.

<sub>📄 **Sources:** FAQ: [antivirus and firewalls](https://doc.qubes-os.org/en/latest/introduction/faq.html#aren-t-antivirus-programs-and-firewalls-enough), [live CD](https://doc.qubes-os.org/en/latest/introduction/faq.html#how-does-qubes-os-compare-to-using-a-live-cd-os), [VMs in a conventional OS](https://doc.qubes-os.org/en/latest/introduction/faq.html#how-does-qubes-os-compare-to-running-vms-in-a-conventional-os), [separate physical machine](https://doc.qubes-os.org/en/latest/introduction/faq.html#how-does-qubes-os-compare-to-using-a-separate-physical-machine)</sub>

### 1.8 Who it fits

> 💭 **Analysis**, built on the facts above.

| Likely a good fit | Likely a poor fit |
|---|---|
| People who handle sensitive data or may be targeted. The docs name journalists, activists, whistleblowers and researchers. | GPU-heavy work: games, video editing, 3D, GPU computing |
| Work that splits naturally: clients, projects, admin credentials, personal life | Computers without VT-d, with Nvidia graphics, or not known to work with Qubes |
| People at ease with Linux and a terminal | Shared computers, or settings that require Secure Boot |
| Teams that can absorb regular updates, restarts and upgrades | People who need everything to "just work", or who rely on paid support |

> [!NOTE]
> The project says that the Freedom of the Press Foundation, Mullvad and Let's Encrypt rely on Qubes, and names security experts who use and recommend it. These are the project's own claims; we haven't checked them.

<sub>📄 **Sources:** [Introduction: made to support vulnerable users and power users alike](https://doc.qubes-os.org/en/latest/introduction/intro.html#made-to-support-vulnerable-users-and-power-users-alike) · [System requirements](https://doc.qubes-os.org/en/latest/user/hardware/system-requirements.html)</sub>

### 1.9 Proposal: a time-boxed pilot

> [!TIP]
> 💭 **Our proposal:** study the remaining "must" topics, run a four-week pilot on spare hardware, then decide together.

```mermaid
flowchart LR
    study["📖 Study<br/>the must topics in Part IV"] --> pilot["🧪 Pilot<br/>4 weeks, 1 or 2 volunteers,<br/>spare computers"]
    pilot --> review["📝 Review<br/>results against the criteria"]
    review --> decide{"Decide"}
    decide --> some["Adopt for some roles"]
    decide --> all["Adopt widely,<br/>with a standard setup"]
    decide --> stop["Stop, or wait"]
```

| | 💭 Pilot plan |
|---|---|
| **Who** | One or two volunteers, ideally at ease with Linux |
| **Computers** | Spare ones, never someone's only computer: a certified model, or one checked against the hardware compatibility list ([3.2](#32-hardware)) |
| **Before** | Study the "must" topics of [Part IV](#part-iv-daily-use-to-study-next), about 29,000 words of docs. List each volunteer's daily workflows. |
| **Week 1** | Install by following [Part III](#part-iii-installation-runbook); set up qubes and templates |
| **Weeks 2 to 4** | Do the daily work in Qubes; log every problem and the time spent on maintenance |
| **Stop early if** | A must-have workflow is impossible, the hardware has a blocking problem with no fix, or maintenance takes more time than we accept |
| **Output** | A short report, plus a proposed standard setup: hardware, qube layout, templates, backup routine |

**Success criteria**

- [ ] Installed and verified by following Part III, without outside help
- [ ] The hardware works: Wi-Fi, suspend and resume, external displays, audio, webcam, the USB devices we use
- [ ] Every listed daily workflow runs in Qubes
- [ ] Performance is acceptable for those workflows
- [ ] A backup and a test restore succeed
- [ ] Updates applied at least weekly, with the time logged

### 1.10 Questions for the team

- [ ] **Threats.** What are we defending against: malware from the web and email, targeted attacks, theft, physical tampering, network surveillance? The answer decides how strict to be about USB devices, Anti Evil Maid and Whonix.
- [ ] **Workflows.** Which daily tasks are must-haves? Video calls, specific apps, Windows-only software, GPU work?
- [ ] **Hardware.** Buy certified computers, reuse ours after checking the compatibility list, or both?
- [ ] **Ownership.** Who maintains the setups and helps colleagues?
- [ ] **Backups.** Where do backups go, and how often?
- [ ] **Layout.** One standard qube layout for everyone, or one per person?
- [ ] **Tolerance.** How much update and restart time per week is acceptable?

<sub>[↑ Back to contents](#contents)</sub>

---

## Part II: How Qubes works

[Core idea](#21-the-core-idea) · [Architecture](#22-the-architecture-on-one-page) · [Qube types](#23-qube-types) · [Templates](#24-templates-where-software-lives) · [Disposables](#25-disposables) · [Networking](#26-networking) · [Moving data](#27-moving-data-between-qubes) · [Desktop and colours](#28-the-desktop-colours-and-trust) · [What you must trust](#29-what-you-must-trust) · [Releases](#210-releases-and-support)

### 2.1 The core idea

- **Security by compartmentalization.** Split activities into isolated qubes so that compromising one doesn't compromise the rest. The FAQ names it as "the main concept behind Qubes".
- **Assume breach.** "Rather than pretend that we can prevent these inevitable vulnerabilities from being exploited, we've designed Qubes under the assumption that they **will** be exploited."
- **Why virtualization.** The project sees it as "currently the only practically viable approach to implementing strong isolation while simultaneously providing compatibility with existing applications and drivers."
- **Why Xen.** The project believes Xen "allows for the creation of more secure systems (i.e. with a much smaller TCB, which translates to a smaller attack surface)" than KVM and other hypervisors.
- **Not one VM per app.** "A typical user would likely need around five qubes." Very cautious users, or high-profile targets, might use a dozen or more.
- **"Qube", not "VM".** Qubes are Xen virtual machines today, but the word is meant to outlast the technology.

<sub>📄 **Sources:** FAQ: [main concept](https://doc.qubes-os.org/en/latest/introduction/faq.html#what-is-the-main-concept-behind-qubes), [virtualization](https://doc.qubes-os.org/en/latest/introduction/faq.html#why-does-qubes-use-virtualization), [Xen](https://doc.qubes-os.org/en/latest/introduction/faq.html#why-does-qubes-use-xen-instead-of-kvm-or-some-other-hypervisor), [one VM per app?](https://doc.qubes-os.org/en/latest/introduction/faq.html#does-qubes-run-every-app-in-a-separate-vm) · [Introduction: compartmentalize your digital life](https://doc.qubes-os.org/en/latest/introduction/intro.html#qubes-allows-you-to-compartmentalize-your-digital-life) · [Glossary](https://doc.qubes-os.org/en/latest/user/reference/glossary.html)</sub>

### 2.2 The architecture on one page

```mermaid
flowchart LR
    internet(("Internet"))
    subgraph hw["Hardware"]
        nic["Network cards"]
        usbc["USB controllers"]
    end
    subgraph svc["Service qubes"]
        sysnet["sys-net<br/>network drivers"]
        sysfw["sys-firewall<br/>firewall rules"]
        sysusb["sys-usb<br/>USB devices"]
    end
    subgraph apps["App qubes"]
        work["work"]
        personal["personal"]
        untrusted["untrusted"]
        vault["vault<br/>offline"]
    end
    tpl[("Templates<br/>fedora-XX, debian-XX")]
    dom0["dom0<br/>admin qube and desktop<br/>no network"]

    internet <--> nic
    nic -. "via the IOMMU" .-> sysnet
    usbc -. "via the IOMMU" .-> sysusb
    sysnet <--> sysfw
    sysfw <--> work
    sysfw <--> personal
    sysfw <--> untrusted
    tpl -. "programs" .-> apps
    dom0 -. "shows their windows,<br/>with coloured frames" .-> apps
```

**In words:** the Xen hypervisor runs on the hardware, under every qube. **dom0** runs the desktop and the admin tools, and has no network. Network cards and USB controllers are handed to service qubes (**sys-net**, **sys-usb**) through the IOMMU, so their drivers run outside dom0. Your **app qubes** reach the Internet through **sys-firewall** and **sys-net**; a **vault** has no network at all. **Templates** supply the programs for app qubes, and service qubes are template-based too.

| Qube | Kind | What it does |
|---|---|---|
| **dom0** | admin qube | Runs the desktop, the window manager and the admin tools. It has direct access to most hardware and no network. Never run user apps in it. |
| **sys-net** | service qube | Holds the network cards and runs their drivers |
| **sys-firewall** | service qube | Sits between your qubes and sys-net, and enforces each qube's firewall rules |
| **sys-usb** | service qube | Holds the USB controllers, and devices such as Bluetooth adapters and built-in cameras |
| **sys-whonix** | service qube | Sends traffic through Tor, if you chose Whonix at setup |
| **work**, **personal**, **untrusted**, **vault** | app qubes | Starter compartments; "there is nothing special about" them. The docs describe vaults as "completely offline qubes that are isolated from the network". |
| **fedora-XX**, **debian-XX** | templates | Provide the programs (the root file system) for the other qubes |

<details>
<summary><b>Under the hood: virtualization modes</b></summary>

| Qubes | Xen mode |
|---|---|
| Most qubes: those without PCI devices | PVH |
| Qubes with PCI devices, such as sys-net and sys-usb | HVM |

Device emulation for HVMs (QEMU) runs in separate helper VMs called *stub domains*, which keeps QEMU out of the trusted computing base ([2.9](#29-what-you-must-trust)). Both modes need the CPU's hardware virtualization (VT-x or AMD-V).

</details>

<sub>📄 **Sources:** [Architecture](https://doc.qubes-os.org/en/latest/developer/system/architecture.html#key-architecture-features) · [Getting started: the basics](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#the-basics), [first boot](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#first-boot) · [Firewall](https://doc.qubes-os.org/en/latest/user/security-in-qubes/firewall.html) · [Installation guide: Initial Setup](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#initial-setup) · [How to organize your qubes](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-organize-your-qubes.html) · FAQ: [virtualization modes](https://doc.qubes-os.org/en/latest/introduction/faq.html#which-virtualization-modes-do-vms-use), [QEMU](https://doc.qubes-os.org/en/latest/introduction/faq.html#is-the-i-o-emulation-component-qemu-part-of-the-trusted-computing-base-tcb)</sub>

### 2.3 Qube types

| Type | What it is | Keeps changes after a restart? |
|---|---|---|
| **Template** | Provides its root file system (its programs) to other qubes. Meant for installing and updating software, not for running it. | Yes |
| **App qube** | Runs your apps and stores your files. Borrows its root file system from its template and owns only `/home` and `/usr/local`. | Only `/home` and `/usr/local` |
| **Disposable** | A stateless qube with a temporary name: `disp` and a random number. It starts with a fresh file system and is destroyed at shutdown. | No |
| **Disposable template** | The app qube that disposables are based on. Set up browser extensions or settings here, and every disposable gets them. | Yes |
| **Named disposable** | A disposable with a permanent name. It starts fresh each time, and isn't tied to the program it was started with. Only one instance runs at a time. | No (the qube itself persists) |
| **Standalone** | Has its own root file system; not based on a template, and not a template | Yes, everything |
| **Service qube** | An app qube whose main job is to serve other qubes, such as sys-net and sys-firewall | Depends on its type |
| **Admin qube** | Administers the system. dom0 is the only one in a default installation. | Yes |
| **Interface qube** | Handles the display and some system management. dom0 is the only one in a default installation. | Yes |
| **Management qube** | Used to automate the system's configuration with Salt | n/a |

> [!TIP]
> Forum posts and older pages use earlier names: **AppVM** or **TemplateBasedVM** (app qube), **TemplateVM** (template), **DisposableVM** or **DispVM** (disposable), **DVM template** (disposable template), **StandaloneVM** (standalone) and **GuiVM** or **GUI domain** (interface qube). The net qube setting is still named `netvm` internally, as in `qvm-prefs <qube> netvm <net-qube>`.

<sub>📄 **Sources:** [Glossary: qube types and properties](https://doc.qubes-os.org/en/latest/user/reference/glossary.html#qube-types-and-properties)</sub>

### 2.4 Templates: where software lives

```mermaid
flowchart TB
    tpl[("Template: fedora-XX<br/>the programs")]
    subgraph work["App qube: work"]
        w1["root file system<br/>shared from the template,<br/>changes vanish at restart"]
        w2["/home and /usr/local<br/>kept"]
    end
    subgraph personal["App qube: personal"]
        p1["root file system<br/>shared from the template,<br/>changes vanish at restart"]
        p2["/home and /usr/local<br/>kept"]
    end
    tpl --> w1
    tpl --> p1
```

- **Install software in the template, run it in app qubes.** Software installed inside an app qube is gone after a restart; the FAQ says it "must be installed in the template".
- **One update, many qubes.** Updating a template updates every qube based on it, once those qubes restart.
- **A qube can't modify its template.** If an app qube is compromised, its template and the other qubes based on it stay safe.
- **Little disk space per qube.** Each app qube only needs room for its own data.
- **No chains.** A template can't be based on another template.

> 💭 **Analysis.** A template is a dependency shared by every qube based on it. A malicious package installed in a template reaches all of them, so templates deserve the same care as dom0 updates. Separate templates for different trust levels may be worth it; we'll check what the docs advise ([4.8](#48-templates-and-other-systems)).

<sub>📄 **Sources:** [Glossary](https://doc.qubes-os.org/en/latest/user/reference/glossary.html#qube-types-and-properties) · [Getting started: the basics](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#the-basics) · FAQ: [software gone after restarting](https://doc.qubes-os.org/en/latest/introduction/faq.html#software-installed-in-a-qube-is-gone-after-restarting-why), [disk space per qube](https://doc.qubes-os.org/en/latest/introduction/faq.html#how-much-disk-space-does-each-qube-require)</sub>

### 2.5 Disposables

- **Fresh every time.** A disposable starts from the same clean file system each time and is deleted when it shuts down. Its name is temporary: `disp` and a random number.
- **Several at once.** Many disposables based on the same disposable template can run together.
- **A chain of three.** Each disposable is based on a *disposable template*, an ordinary app qube that is itself based on a regular template. What you set up in the disposable template appears in every disposable.
- **Named disposables** keep a permanent name but start fresh each time. The glossary notes they suit some service qubes, which combine permanently assigned devices with a throwaway state.
- **Faster start.** New in 4.3, *preloaded* disposables are started in the background ahead of time, if the computer has enough memory.
- **Not a privacy tool.** The FAQ says disposables carry no special privacy properties ([1.4](#14-what-it-does-not-protect-you-from)).

> [!WARNING]
> Closing the **first** application you opened in a disposable shuts the whole qube down, and anything not copied out is lost. If you chose "edit in disposable" and saved, your changes are copied back automatically.

<sub>📄 **Sources:** [Glossary: disposable, disposable template, named disposable](https://doc.qubes-os.org/en/latest/user/reference/glossary.html#qube-types-and-properties) · [R4.3 release notes](https://doc.qubes-os.org/en/latest/developer/releases/4_3/release-notes.html#major-features-and-improvements-since-qubes-4-2) · [Installation guide: Initial Setup](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#initial-setup) · [FAQ: privacy outside Whonix](https://doc.qubes-os.org/en/latest/introduction/faq.html#what-about-privacy-in-non-whonix-qubes)</sub>

### 2.6 Networking

- **Each qube has a *net qube*,** the service qube that gives it network access. A qube whose net qube is set to *None* is offline, cut off from all networking.
- **The default path:** `app qube → sys-firewall → sys-net → Internet`. Qubes shouldn't connect to sys-net directly, but through a firewall qube first.
- **Firewall rules are per qube** and are enforced by its net qube, usually sys-firewall.
- **More than one net qube is possible.** A compromised sys-net can't use its position to attack qubes behind a *different* net qube, or offline qubes.
- **dom0 has no network**, by design. It still receives updates; how that works is in "Dom0 secure updates", which we haven't studied yet ([4.1](#41-updating)).
- **Tor:** if chosen at setup, sys-whonix routes traffic through Tor for the qubes that use it.

<sub>📄 **Sources:** [Glossary: net qube](https://doc.qubes-os.org/en/latest/user/reference/glossary.html#qube-types-and-properties) · [Firewall](https://doc.qubes-os.org/en/latest/user/security-in-qubes/firewall.html) · [Security-critical code: networking](https://doc.qubes-os.org/en/latest/developer/system/security-critical-code.html#attacks-on-networking-components) · [Getting started: the basics](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#the-basics)</sub>

### 2.7 Moving data between qubes

Qubes are isolated, so data moves between them only through tools that you trigger yourself.

**Text, through the global clipboard** (plain text only):

```mermaid
sequenceDiagram
    actor You
    participant A as Qube A (source)
    participant G as Global clipboard
    participant B as Qube B (target)
    You->>A: Ctrl+C, a normal copy
    You->>G: Ctrl+Shift+C, with qube A in focus
    A->>G: text copied to the global clipboard
    You->>B: Ctrl+Shift+V, with qube B in focus
    G->>B: text handed to qube B, global clipboard wiped
    You->>B: Ctrl+V, a normal paste
```

- You can't paste back into the qube you copied from.
- Only the target you pick gets the text, and the global clipboard is wiped right after. Without this, a password copied from the vault would reach every running qube, including untrusted ones such as sys-net.
- Pasted text stays in the target qube until you copy something else or restart it. Enable the `gui-agent-clipboard-wipe` service to wipe it a minute after the last paste.
- The shortcuts can be changed in *Qubes OS Global Config*, on the Clipboard tab.

**Files:** in the source qube's file manager, right-click a file and choose **Copy to Other AppVM…** or **Move to Other AppVM…**. A dialog in dom0 asks for the target qube, and the file lands in `/home/user/QubesIncoming/<source qube>/`. On the command line: `qvm-copy` and `qvm-move`. The transfer uses Xen shared memory rather than virtual disks, so the target never has to parse untrusted partitions or file systems.

> [!CAUTION]
> **Copy only from more trusted to less trusted qubes.** Text or a file from a less trusted qube can carry an exploit for software in the target qube; the docs' examples are a pasted "link" that attacks a word processor, and a JPEG that attacks an image viewer. The same risk exists between air-gapped computers.

What Qubes offers for opening untrusted files safely (disposables, PDF and image converters) and for copying from dom0 is still to study ([4.4](#44-disposables-and-moving-data)). Which qube may talk to which, for file copies and other services, is set by **policies**: rule files in `/etc/qubes/policy.d` ([4.11](#411-automation-policies-and-administration)).

<sub>📄 **Sources:** [How to copy and paste text](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-copy-and-paste-text.html) · [How to copy and move files](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-copy-and-move-files.html) · [Glossary: policies](https://doc.qubes-os.org/en/latest/user/reference/glossary.html#other-terms)</sub>

### 2.8 The desktop, colours and trust

**One desktop for every qube.** Windows from all qubes appear side by side. Each window's frame has its qube's colour, chosen by you from a fixed set.

| Colour | Common meaning (a convention only) |
|---|---|
| 🔴 Red | Untrusted, dangerous |
| 🟠 🟡 Orange, yellow | In between |
| 🟢 Green | Safe, trusted |
| 🔵 Blue | More trusted than green |
| ⚫ Black | Ultimately trusted |

"The system itself does not treat the colors differently - they're all equally safe on their own." Two identical qubes, one black and one red, are the same until you use them differently.

**The top bar** has the App Menu (apps per qube, a dom0 terminal, admin tools), the task bar, virtual desktops ("Spaces", which give no security isolation) and the tray. Qubes adds its own tray widgets:

| Widget | What it does |
|---|---|
| Domains | Start and stop qubes; watch RAM and CPU use |
| Devices | Attach and detach USB drives, cameras and other devices |
| Clipboard | Copy text between qubes, including from dom0 |
| Updater | Says when updates are available and installs them |
| Disk Space | Shows storage use and warns when space runs low |
| Whonix SDWDate | Controls the Tor connection in sys-whonix |

**Qube Manager** lists every qube, running or not: App Menu → Settings → Qubes Tools → Qube Manager. **Everything can also be done on the command line**, for example `qvm-create`, `qvm-remove` and `qvm-ls` in a dom0 terminal. The desktop is Xfce by default; KDE, i3 and AwesomeWM are supported.

> [!NOTE]
> ⚠️ The getting-started page still describes "the bar at the top of your screen in Qubes 4.2", and tells you to create qubes with "Create Qubes VM", which 4.3 retired. The next line, and the 4.3 release notes, use **Create New Qube** ([5.2](#52-known-doc-inconsistencies)).

<sub>📄 **Sources:** Getting started: [colour and security](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#color-security), [user interface](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#user-interface), [Qube Manager](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#qube-manager), [command-line interface](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#command-line-interface), [adding, removing and listing qubes](https://doc.qubes-os.org/en/latest/introduction/getting-started.html#adding-removing-and-listing-qubes) · [R4.3 release notes](https://doc.qubes-os.org/en/latest/developer/releases/4_3/release-notes.html)</sub>

### 2.9 What you must trust

The **trusted computing base (TCB)** is the code whose compromise breaks the whole system. Keeping it small is one of the project's main goals.

- **Its size, per the project:** "on the order of hundreds of thousands of lines of C code", against "tens of *millions*" for the trusted code of Windows, Linux and macOS. Qubes' GUI system adds "only about 2,500 lines of C code" to dom0. These are the project's figures; we haven't measured them.
- **QEMU stays outside it,** thanks to Xen stub domains ([2.2](#22-the-architecture-on-one-page)).
- **Some of it is trusted "more or less 'blindly'".** The project can't afford to audit everything: Xen, Xen's xenstore and block backends in dom0, RPM's signature checks on dom0 updates and, to a degree, dom0's log viewers.
- **Software vendors.** Isolation can't fix backdoored apps, so "we must trust at least some of the vendors". In practice that means the Fedora Project, and the update tools in the qubes (`dnf` and `rpm`) must be trustworthy too.
- **dom0 stays on an older Fedora.** dom0 is on Fedora 41, older than the Fedora releases supported for templates (43 and 44). The docs explain that qubes can reach only a few dom0 interfaces, and that Qubes updates those itself, so "we consider it safe to continue using a given base distribution in dom0 even after it has reached end-of-life (EOL)."

<details>
<summary><b>The full list of security-critical components</b></summary>

**Written by the Qubes project:**

- the dom0 side of the `libvchan` library
- the dom0 side of the GUI virtualization (`qubes-guid`) and of the sound virtualization (`pacat-simple-vchan`)
- the dom0 side of qrexec (`qrexec_daemon`)
- the memory manager in dom0 (`qmemman`)
- two services that run in dom0: `qubes.ReceiveUpdates` and `qubes.SyncAppMenus`
- `qubes.Filecopy`, which runs in qubes: it "could allow one VM to compromise another if the user allows a file copy operation to be performed between them"

**From other projects:**

- the Xen hypervisor
- Xen's xenstore backend in dom0
- Xen's block backend in dom0's kernel
- RPM in dom0, which checks the signatures on dom0 updates
- "somewhat trusted": dom0 log viewers that parse logs the qubes can influence

</details>

<sub>📄 **Sources:** [Security-critical code](https://doc.qubes-os.org/en/latest/developer/system/security-critical-code.html) · FAQ: [GUI virtualization](https://doc.qubes-os.org/en/latest/introduction/faq.html#what-s-so-special-about-qubes-gui-virtualization), [QEMU](https://doc.qubes-os.org/en/latest/introduction/faq.html#is-the-i-o-emulation-component-qemu-part-of-the-trusted-computing-base-tcb) · [Supported releases: dom0 and EOL](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/supported-releases.html#note-on-dom0-and-eol)</sub>

### 2.10 Releases and support

- **Each release is supported for six months** after the next major or minor release comes out.
- **Patch releases aren't separate releases.** 4.3.2 means 4.3 plus updates up to a point; installing 4.3 and fully updating it gives the same system.
- **Templates follow their distribution.** Qubes stops supporting a template when its Fedora or Debian release reaches end of life; for Debian, that's the regular end-of-life date, not the long-term support one. The Whonix Project sets its own policy for Whonix templates.
- **Staying informed.** The **qubes-announce** list carries only security bulletins, new stable releases and end-of-life notices. Only the core team can post to it. To subscribe, send a blank email to `qubes-announce+subscribe@googlegroups.com`; no Google account is needed. Canaries, summaries of Xen security advisories (XSAs), template releases and end-of-life notices appear in the [Qubes News feed](https://www.qubes-os.org/feed.xml). The [XSA tracker](https://www.qubes-os.org/security/xsa/) shows which Xen advisories affect Qubes.

| Release | Supported from | Until | dom0 runs |
|---|---|---|---|
| 4.0 | 2018-03-28 | 2022-08-04 | Fedora 25 |
| 4.1 | 2022-02-04 | 2024-06-18 | Fedora 32 |
| 4.2 | 2023-12-18 | 2026-06-21 | Fedora 37 |
| **4.3** | **2025-12-21** | **not set yet** | **Fedora 41** |

<details>
<summary><b>Older releases</b></summary>

| Release | Supported from | Until | dom0 runs |
|---|---|---|---|
| 1 | 2012-09-03 | 2015-03-26 | Fedora 13 |
| 2 | 2014-09-26 | 2016-04-01 | Fedora 18 |
| 3.0 | 2015-10-01 | 2016-09-09 | Fedora 20 |
| 3.1 | 2016-03-09 | 2017-03-29 | Fedora 20 |
| 3.2 | 2016-09-29 | 2019-03-28 | Fedora 23 |

</details>

<sub>📄 **Sources:** [Supported releases](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/supported-releases.html) · [Support: qubes-announce](https://doc.qubes-os.org/en/latest/introduction/support.html#qubes-announce) · [Installation guide: next steps](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#next-steps) · [FAQ: Xen security advisories](https://doc.qubes-os.org/en/latest/introduction/faq.html#how-is-qubes-affected-by-xen-security-advisories-xsas)</sub>

<sub>[↑ Back to contents](#contents)</sub>

---

## Part III: Installation runbook

[Overview](#31-the-path-at-a-glance) · [Hardware](#32-hardware) · [Threat model](#33-installation-threat-model) · [Download and verify](#34-download-and-verify-the-iso) · [USB drive](#35-write-the-usb-drive) · [Firmware](#36-firmware-settings-and-the-boot-menu) · [Installer](#37-the-installer) · [First boot](#38-first-boot-and-initial-setup) · [After installing](#39-right-after-installing) · [Boot security](#310-boot-security-in-depth) · [Dual boot](#311-dual-booting) · [Checklist](#312-installation-checklist)

> [!IMPORTANT]
> Written for **Qubes OS 4.3.2**. Read [3.2](#32-hardware) and [3.3](#33-installation-threat-model) before buying or wiping anything. Then follow 3.4 to 3.9 in order, and tick off the [checklist](#312-installation-checklist) as you go.

### 3.1 The path at a glance

```mermaid
flowchart LR
    hw["1 · Check<br/>the hardware"] --> dl["2 · Download<br/>and verify"]
    dl --> usb["3 · Write<br/>the USB drive"]
    usb --> fw["4 · Firmware<br/>settings"]
    fw --> inst["5 · Run<br/>the installer"]
    inst --> setup["6 · Initial<br/>Setup"]
    setup --> post["7 · Update,<br/>subscribe, back up"]
```

| # | Phase | Done when | Section |
|---|---|---|---|
| 1 | Check the hardware | The CPU has VT-x/AMD-V with EPT/RVI, and VT-d/AMD-Vi. At least 6 GB of RAM (16 GB recommended) and 32 GB free (128 GB on a fast SSD recommended). | [3.2](#32-hardware) |
| 2 | Download and verify | `gpg` prints `Good signature from "Qubes OS Release 4.3 Signing Key"` | [3.4](#34-download-and-verify-the-iso) |
| 3 | Write the USB drive | The ISO is written to the whole device, with `dd` or with Rufus in DD mode | [3.5](#35-write-the-usb-drive) |
| 4 | Firmware settings | Virtualization on, Secure Boot off, the computer boots from the USB drive | [3.6](#36-firmware-settings-and-the-boot-menu) |
| 5 | Run the installer | The IOMMU check passes, the installation finishes, you reboot | [3.6](#36-firmware-settings-and-the-boot-menu), [3.7](#37-the-installer) |
| 6 | Initial Setup | The login screen appears | [3.8](#38-first-boot-and-initial-setup) |
| 7 | After installing | Fully updated, subscribed to qubes-announce, first backup done | [3.9](#39-right-after-installing) |

### 3.2 Hardware

| | Minimum | Recommended |
|---|---|---|
| **CPU** | 64-bit Intel or AMD with **VT-x + EPT** or **AMD-V + RVI**, and **VT-d** or **AMD-Vi** (IOMMU) | 64-bit Intel with VT-x + EPT and VT-d, recent enough to still get microcode updates |
| **RAM** | 6 GB | 16 GB |
| **Storage** | 32 GB free | 128 GB free; a fast SSD is strongly recommended |
| **Graphics** | — | Intel integrated graphics, strongly recommended. Nvidia may need a lot of troubleshooting. AMD Radeon isn't formally tested but generally works, especially RX580 and earlier. |
| **Keyboard** | — | A non-USB keyboard, or more than one USB controller |
| **TPM** | — | A TPM with proper BIOS support, which Anti Evil Maid needs |

> [!IMPORTANT]
> The docs call these requirements "necessary, but not sufficient". A computer can meet all of them and still fail to run Qubes, so check the computer itself (below).

<details>
<summary><b>What the CPU features do</b></summary>

- **VT-x / AMD-V: hardware virtualization.** Qubes runs qubes in Xen's PVH and HVM modes, and both need it. Without it, no qubes start in a default installation.
- **EPT / RVI: second-level address translation (SLAT).** The CPU enforces each qube's memory isolation in hardware. The certification page calls the move to this, away from paravirtualization, one of the most important security improvements in Qubes 4.0.
- **VT-d / AMD-Vi: the IOMMU.** It limits what each device can reach in memory through DMA.
  - Without it, any PCI device can read and write all memory.
  - An attacker who controls sys-net could then use a DMA attack to take over dom0, so separate network and USB qubes bring no real security benefit.
  - Qubes' other protections, such as GUI isolation, still work.
- **Chipset support.** VT-d also needs the chipset to support it. Check Intel CPUs on [ark.intel.com](https://ark.intel.com/), and check the chipset in the motherboard or system documentation.

</details>

#### Intel or AMD?

The docs recommend Intel because of how each vendor ships **microcode** fixes, and some CPU vulnerabilities can be fixed only by a microcode update ([1.5](#15-security-record)).

- **Intel:** the operating system can load microcode updates, so the Qubes security team ships them with ordinary updates.
- **AMD client platforms** (as opposed to servers): microcode usually arrives only inside a firmware update. AMD must release the fix, then each computer maker must ship a BIOS/UEFI update. Both steps have often been slow, and some makers never ship the update.

Qubes does run on AMD, but this limits security support. For the same reason, choose a CPU that still receives microcode updates. Intel publishes end-of-support dates, but its list seems to cover only processors that are already, or soon to be, out of support.

#### Choosing a computer

- **[Certified hardware](https://doc.qubes-os.org/en/latest/user/hardware/certified-hardware/certified-hardware.html):** tested by the Qubes developers for major release 4 and sold with Qubes preinstalled. Certification requires open-source boot firmware such as coreboot; non-USB input (PS/2) or a USB controller used only for input; and no built-in USB microphone that can't be switched off physically. It covers the hardware configuration only: the project can't vouch for vendors, or for tampering on the way to you.
- **[Community-recommended hardware](https://forum.qubes-os.org/t/5560):** an unofficial list kept by the community on the forum.
- **[Hardware Compatibility List (HCL)](https://www.qubes-os.org/hcl/):** test reports submitted by users. The project calls it "neither recommended nor disrecommended", and most entries aren't verified. Look for green HVM, IOMMU and TPM columns, and check the CPU, chipset and motherboard data sheets before buying.

<details>
<summary><b>The 13 certified models</b></summary>

- Star Labs: StarFighter, StarBook Horizon, StarBook
- NovaCustom: V54 Series, V56 Series, NV41 Series
- Nitrokey: NitroPad V56, NitroPC Pro 2, NitroPC Pro, NitroPad T430, NitroPad X230
- 3mdeb: Dasharo FidelisGuard Z690
- Insurgo: PrivacyBeast X230

</details>

#### Trying Qubes without touching your main disk

You can install Qubes onto an external USB drive or disk of at least 32 GiB; the docs say this "works very well". Use a fast USB 3.0 drive, which will still be slower than an internal SSD. You need two drives plugged in at once: one holds the installer, the other is the target. The finished drive can then boot on other computers. If that computer also runs another operating system, read [3.11](#311-dual-booting).

> [!IMPORTANT]
> **Qubes can't be installed in a virtual machine.** Nested virtualization isn't supported: Qubes is itself a bare-metal hypervisor and needs to manage the hardware directly.

<sub>📄 **Sources:** [System requirements](https://doc.qubes-os.org/en/latest/user/hardware/system-requirements.html) · [Certified hardware](https://doc.qubes-os.org/en/latest/user/hardware/certified-hardware/certified-hardware.html) · [How to use the HCL](https://doc.qubes-os.org/en/latest/user/hardware/how-to-use-the-hcl.html) · [Installation guide: hardware requirements](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#hardware-requirements) · FAQ: [without VT-x or VT-d?](https://doc.qubes-os.org/en/latest/introduction/faq.html#can-i-install-qubes-on-a-system-without-vt-x-amd-v-or-vt-d-amd-vi-amd-iommu), [why the IOMMU matters](https://doc.qubes-os.org/en/latest/introduction/faq.html#why-is-vt-d-amd-vi-amd-iommu-important), [in a VM?](https://doc.qubes-os.org/en/latest/introduction/faq.html#can-i-install-qubes-in-a-virtual-machine-e-g-on-vmware)</sub>

### 3.3 Installation threat model

The docs raise four concerns about installing safely, plus one point in your favour.

1. **The hardware must already be trustworthy.** No operating system can help on compromised hardware or firmware, and supply-chain attacks can be undetectable. Anti Evil Maid helps *maintain* trust in hardware, not *establish* it. Some users turn to open firmware: [coreboot](https://www.coreboot.org/), [Heads](https://osresearch.net/) or [Skulls](https://github.com/merge/skulls).
2. **The computer you verify on must be trustworthy too.** A compromised computer could claim that a malicious ISO has a good signature. Trusting that computer would need another trusted computer, and so on: the classic "trusting trust" problem. In practice, the installation guide says to use "the most secure existing computer and OS you have" to download, verify and write the ISO.
3. **Distrust the infrastructure.** Hosting providers, CDNs, DNS, package repositories, keyservers, email servers and qubes-os.org itself may be compromised; the docs say the site "will surely be compromised one day". Qubes doesn't try to make that infrastructure trustworthy. It relies on signatures you check yourself, so treat every downloaded file as possibly malicious until verified.
4. **The installation medium matters:**

| | USB drive | Optical disc (dual-layer DVD or Blu-ray) |
|---|---|---|
| **For** | Works with a USB qube. Drives come in many sizes, so the ISO is easy to fit. | Can be truly read-only, so the image can't be altered after writing, and you can verify it on several computers. |
| **Against** | **Rewritable:** a compromised computer it's plugged into can alter the image later. **Untrustworthy firmware:** a drive can be malicious even when new, and a compromised computer can rewrite its firmware ("BadUSB"). Installing from such a drive can compromise a brand-new installation. | **Fixed capacity.** **Xen can't pass disc burning through to a qube:** from Qubes you can burn only with a USB optical drive, or a SATA drive on a secondary SATA controller assigned to a qube. Burning from dom0 means copying an untrusted ISO into dom0, which breaks the security model. |

The docs' suggestion: a USB drive with non-rewritable (or at least cryptographically signed) firmware and a physical write-protect switch "might be the best option".

**In your favour: the installer is completely offline.** It doesn't even load network drivers, so nothing can leak or attack over the network during installation.

> [!NOTE]
> **What a signature proves.** A good signature proves **authenticity** (the Qubes release key made it) and **integrity** (the file hasn't changed since it was signed). It doesn't prove the file is harmless; that rests on your decision to trust the Qubes project.

<sub>📄 **Sources:** [Installation security](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/install-security.html) · [What signatures can and cannot prove](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#what-digital-signatures-can-and-cannot-prove) · FAQ: [distrust the infrastructure](https://doc.qubes-os.org/en/latest/introduction/faq.html#what-does-it-mean-to-distrust-the-infrastructure), [should I trust this website?](https://doc.qubes-os.org/en/latest/introduction/faq.html#should-i-trust-this-website) · [Installation guide: installation summary](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#installation-summary)</sub>

### 3.4 Download and verify the ISO

#### What to download

From the [downloads page](https://www.qubes-os.org/downloads/):

| File | What it is |
|---|---|
| `Qubes-R4.3.2-x86_64.iso` | The installer image: 7.9 GiB (8,459,569,152 bytes) |
| `Qubes-R4.3.2-x86_64.iso.asc` | The detached signature: the file you verify against |
| `qubes-release-4.3-signing-key.asc` | The release signing key. Also on the [Qubes keyserver](https://keys.qubes-os.org/keys/) and in the security pack. |
| `Qubes-R4.3.2-x86_64.iso.DIGESTS` | Optional: hash values |

Sources: ftp.qubes-os.org, mirrors.edge.kernel.org, ftp.halifax.rwth-aachen.de (plain HTTP), or the BitTorrent file. If a download breaks off, resume it with `wget --continue`, a download manager, or BitTorrent.

> 💭 **Analysis.** Any mirror is fine, even plain HTTP: the signature check doesn't depend on how the file reached you.

#### The chain of trust

```mermaid
flowchart TD
    you["Your own check of the fingerprint,<br/>from several independent sources"]
    qmsk["Qubes Master Signing Key (QMSK)<br/>kept on an air-gapped machine, never expires"]
    rsk["Qubes OS Release 4.3 Signing Key"]
    iso["Qubes-R4.3.2-x86_64.iso"]
    you -- "authenticates" --> qmsk
    qmsk -- "signs" --> rsk
    rsk -- "signs, in the .asc file" --> iso
```

You authenticate the master key yourself, once, by its fingerprint. GnuPG then checks everything below it.

#### Step 0: install OpenPGP software

- **Linux:** GnuPG, run as `gpg2`. If `gpg2` doesn't exist, use `gpg`.
- **macOS:** GPG Suite.
- **Windows:** Gpg4win, run from `cmd.exe`.

#### Step 1: import the Qubes Master Signing Key

The simplest way is to fetch it from the Qubes keyserver:

```bash
gpg2 --fetch-keys https://keys.qubes-os.org/keys/qubes-master-signing-key.asc
```

<details>
<summary><b>Other ways to import it</b></summary>

```bash
# Fedora: from the distribution-gpg-keys package
sudo dnf install distribution-gpg-keys
gpg2 --import /usr/share/distribution-gpg-keys/qubes/*
```

```bash
# From a public keyserver
gpg2 --keyserver-options no-self-sigs-only,no-import-clean --keyserver hkp://keyserver.ubuntu.com --recv-keys 0x427F11FD0FAA4B080123F01CDDFA1A3E36879494
```

```bash
# From a downloaded copy (from the security pack, the Qubes keyserver, or the mailing-list posts)
gpg2 --import qubes-master-signing-key.asc
```

On Debian, the key may already be in your keyring. Inside an existing Qubes system, every qube except dom0 has it at `/usr/share/qubes/qubes-master-key.asc`.

</details>

#### Step 2: authenticate the fingerprint

> [!IMPORTANT]
> **This is the step that matters.** Anyone can create a key named "Qubes Master Signing Key" with the short ID `0x36879494`, so only the full 40-character fingerprint counts.

```bash
gpg2 --fingerprint "Qubes Master Signing Key"
```

The docs give it as:

```text
427F 11FD 0FAA 4B08 0123  F01C DDFA 1A3E 3687 9494
```

Don't rely on any single source for it, not even the docs site over HTTPS: the site could be compromised. Collect the fingerprint from several independent sources, in several ways, and check that every character matches, in the same order. Spaces, letter case and a `0x` prefix don't matter. The docs suggest:

- mailing-list posts, forums, social media and personal websites
- PDFs, photos and videos where it appears (talk slides, a conference recording, even a T-shirt)
- asking people to post it on mailing lists, forums and chat rooms
- old Qubes ISOs from different sources, which include the key
- repeating the checks over Tor, VPNs, other networks and other devices
- confirming it with people you know, by phone, message or in person

Once you're confident, keep your trusted copy of the fingerprint somewhere safe.

#### Step 3: give the master key ultimate trust

Run `edit-key`, then enter `fpr`, `trust` and `q` at the `gpg>` prompt:

```text
gpg2 --edit-key 0x427F11FD0FAA4B080123F01CDDFA1A3E36879494
gpg> fpr
gpg> trust
     (choose 5 = "I trust ultimately", then confirm with y)
gpg> q
```

Check that the key now shows `[ultimate]`:

```bash
gpg2 -k "Qubes Master Signing Key"
```

#### Step 4: import the release key and check its signature

```bash
gpg2 --keyserver-options no-self-sigs-only,no-import-clean --import ./qubes-release-4.3-signing-key.asc
```

Or fetch it:

```bash
gpg2 --keyserver-options no-self-sigs-only,no-import-clean --fetch-keys https://keys.qubes-os.org/keys/qubes-release-4.3-signing-key.asc
```

Then check its signatures:

```bash
gpg2 --check-signatures "Qubes OS Release 4.3 Signing Key"
```

Look for a line from `Qubes Master Signing Key` that starts with **`sig!`**: `sig!` means a valid signature, `sig-` a bad one, and `sig%` an error. Then `gpg2 -k "Qubes OS Release 4.3 Signing Key"` should show trust `[full]` or higher.

#### Step 5: verify the ISO

Put the ISO and its `.asc` file in the same folder, go to that folder, and run:

```bash
gpg2 -v --verify Qubes-R4.3.2-x86_64.iso.asc Qubes-R4.3.2-x86_64.iso
```

> [!IMPORTANT]
> You need this line: `Good signature from "Qubes OS Release 4.3 Signing Key"`. If it isn't there, don't install. See [When signature checks fail](#when-signature-checks-fail).

For comparison only, we checked the key fingerprints and the ISO's SHA-256 ourselves ([5.5](#55-fact-check-log)). That doesn't replace your own check in step 2.

#### When signature checks fail

| Message | Meaning and fix |
|---|---|
| `Can't check signature: public key not found` | You don't have the release key. Do step 4. |
| `BAD signature from "Qubes OS Release X Signing Key"` | Wrong files, the wrong command, or a corrupt or incomplete download. Download the signature again from a different source, then the ISO if needed. |
| `WARNING: This key is not certified with a trusted signature!` | GnuPG can't trace the key to a trusted master key: it's missing, or its trust isn't set. Redo steps 1 to 3. |
| `no valid OpenPGP data found` | Wrong signature file, or arguments in the wrong order. The signature file goes first. |
| `X signature not checked due to a missing key` | Other people's signatures on the key. Harmless for verifying the ISO. |
| `No such file or directory`, `can't open signed data`, `file open error` | The files aren't in the current folder. |
| `bash: gpg2: command not found` | Install GnuPG, or use `gpg`. |

<sub>📄 **Sources:** [Verifying signatures](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html) ([OpenPGP software](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#openpgp-software), [master key](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#how-to-import-and-authenticate-the-qubes-master-signing-key), [release keys](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#how-to-import-and-authenticate-release-signing-keys), [ISO signatures](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#how-to-verify-detached-pgp-signatures-on-qubes-isos), [troubleshooting](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#troubleshooting-faq)) · [Qubes security pack](https://doc.qubes-os.org/en/latest/project-security/security-pack.html) · [Downloads page](https://www.qubes-os.org/downloads/) and its data, [`_data/downloads.yml`](https://github.com/QubesOS/qubesos.github.io/blob/master/_data/downloads.yml)</sub>

### 3.5 Write the USB drive

> [!WARNING]
> The 4.3.2 ISO is 8.46 GB (7.9 GiB), so it doesn't fit on an "8 GB" drive; 💭 use 16 GB or more. **Writing the image erases everything on the drive**, and choosing the wrong device destroys that device's data. Back up first.

**On Linux:**

```bash
sudo dd if=Qubes-R4.3.2-x86_64.iso of=/dev/sdY status=progress bs=1M conv=fsync
```

- Replace `/dev/sdY` with the USB drive, and write to the **whole device** (`/dev/sdc`), not to a partition (`/dev/sdc1`).
- 💭 Run `lsblk` before and after plugging the drive in, to see which device it is.
- From inside Qubes, attach the whole device to a qube. It then appears as a device such as `/dev/xvdi`; don't write to a partition such as `/dev/xvdi1`.

**On Windows**, use [Rufus](https://rufus.ie/): select the Qubes ISO, press START, and when Rufus asks, choose **"Write in DD Image mode"**. A drive written with Rufus can't use the "Test this media and install Qubes OS" boot option; choose "Install Qubes OS" instead.

**If the installer won't boot or fails,** rewrite the drive with another tool. `dd` is recommended; Rufus, balenaEtcher and GNOME Disks are the alternatives.

<details>
<summary><b>Optional, advanced: re-verify the written drive</b></summary>

A compromised computer could let your ISO check pass, then quietly alter the data while writing the drive. To rule that out:

1. Unplug the drive and flip its write-protect switch.
2. Move to a different computer, ideally an offline one that has never seen the ISO. If you can't, use a fresh offline VM with too little storage to hold the ISO.
3. Read back exactly as many bytes as the ISO has, and check them against the signature. That computer needs the release key ([step 4](#step-4-import-the-release-key-and-check-its-signature)):

```bash
dd if=/dev/sdX bs=1M count=8459569152 iflag=count_bytes | gpg -v --verify Qubes-R4.3.2-x86_64.iso.asc -
```

- `8459569152` is the size in bytes of the 4.3.2 ISO, from the downloads page. On the computer that has the ISO, `stat -c %s Qubes-R4.3.2-x86_64.iso` also prints it.
- The final `-` tells gpg to read the signed data from the pipe. Look for `Good signature`.
- 💭 Reading `/dev/sdX` usually needs root, so you may need `sudo dd …`. Leave `gpg` unprefixed, so that it uses your own keyring.

</details>

<sub>📄 **Sources:** Installation guide: [Linux ISO to USB](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#linux-iso-to-usb), [Windows ISO to USB](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#windows-iso-to-usb) · [Re-verifying installation media](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#how-to-re-verify-installation-media-after-writing) · [Installation troubleshooting: USB stick](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#trouble-installing-from-usb-stick)</sub>

### 3.6 Firmware settings and the boot menu

1. **Enter the firmware setup.** With the computer off, plug in the USB drive. Press the power button, then press the setup key repeatedly; common keys are Esc, Del and F10. If unsure, search for "*your model* BIOS key".
2. **Enable virtualization:** **VT-x** and **VT-d** on Intel; **AMD-V** and **AMD-Vi** (IOMMU) on AMD. Without VT-d or AMD-Vi, Qubes can't isolate devices. 💭 Names and menus vary by vendor; look under menus such as Advanced, CPU configuration, Chipset or Security.
3. **Disable Secure Boot** on UEFI computers. Qubes won't boot with it on ([3.10](#310-boot-security-in-depth) explains why).
4. **Boot from the USB drive.** Put it first in the boot order, or pick it from the one-time boot menu. If Windows 10 is installed, you may need its "advanced reboot" to change the boot order.
5. **Save and reboot.**

**The boot menu.** Move with the arrow keys; press Tab to see an entry's boot options.

| Entry | When to use it |
|---|---|
| Install Qubes OS | A normal install. Use this with a drive written by Rufus. |
| **Test this media and install Qubes OS** | **Recommended.** Checks the installer drive first. |
| Troubleshooting - verbose boot | Shows boot messages, to diagnose failures |
| Rescue a Qubes OS system | Repairs an existing installation. Several UEFI fixes start here. |
| Install Qubes OS … using kernel-latest | For hardware too new for the default kernel. Less well tested. ⚠️ The docs label it "4.2.1". |

**The compatibility check.** The installer loads Xen first, and you choose a language. It then checks whether the IOMMU is active. If not, you see: *"Unsupported Hardware Detected. Missing features: IOMMU/VT-d/AMD-Vi, Interrupt Remapping."*

- Usually VT-d or AMD-Vi is just switched off in the firmware: go back and turn it on.
- If the hardware really lacks it, Qubes still installs, but you lose strict isolation of network and USB hardware.
- For when sys-net and sys-usb then fail to start, the docs give a workaround written for Qubes 4.1 ⚠️: switch them to PV mode and add `qubes.enable_insecure_pv_passthrough` to the kernel command line. This lets those two qubes take over the whole system.

If you reach the installer's graphical screen and pass this check, the docs say Qubes "is likely to work on your system".

<sub>📄 **Sources:** Installation guide: [getting to the boot screen](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#getting-to-the-boot-screen), [installer home screen](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#the-installer-home-screen) · [Installation troubleshooting: "Unsupported Hardware Detected"](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#unsupported-hardware-detected-error)</sub>

### 3.7 The installer

Qubes uses Anaconda, the same installer as Fedora.

1. **Language**, then the compatibility check above.
2. **Installation Summary.** The only required choice is the target disk.
3. **Localization.** Add keyboard layouts and languages, and set the time and date. 💭 You type your encryption passphrase with this layout, so make sure it matches your physical keyboard; the docs make the same point when you set the passphrase.
4. **Installation Destination.** Choose an internal or external drive with **at least 32 GiB** free; it can't be the installer drive itself. Qubes encrypts everything except `/boot` with LUKS/dm-crypt. If you see "An unknown error has occurred" on a drive that already holds data, wipe the drive or delete its partitions, then restart the installer.
5. **User Creation.** Qubes is single-user: you create one local, offline account in dom0. It has full administrator rights and a password, which should be complex. The root account stays disabled.
6. **Begin Installation.** Wait for it to finish, then **Reboot System**.

> [!WARNING]
> - **Choosing the wrong disk can destroy its data.** Back up first.
> - **The disk encryption passphrase can't be recovered if you forget it.** Make it complex, and make sure you can type it.

> [!CAUTION]
> **Before rebooting,** remove the installer drive (or it boots again), and unplug USB devices you don't need, such as security keys or a spare mouse or keyboard. Keep a USB keyboard or mouse plugged in if it's your only one. Leftover devices matter: setup may then let USB input control dom0 so that they keep working, which lowers security.

<sub>📄 **Sources:** Installation guide: [installation](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#installation), [destination](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#installation-destination), [user account](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#create-your-user-account), [begin installation](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#begin-installation) · [Installation troubleshooting: unknown error](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#an-unknown-error-has-occurred-error-during-installation)</sub>

### 3.8 First boot and Initial Setup

At first boot you see the GRUB menu, then the disk passphrase prompt, then **Initial Setup**. A "Failed to start Load Kernel Modules" message during boot is cosmetic; the FAQ says to ignore it.

#### Initial Setup options

| Option | What the docs say | 💭 Pilot choice |
|---|---|---|
| **Templates** | Choose which templates to install and which is the default. You can change this later. | Keep what's proposed |
| **Create default system qubes** (sys-net, sys-firewall, default DispVM) | The core qubes, required for internet access | Yes |
| ↳ Make sys-firewall and sys-usb disposable | **On by default.** They start fresh each time. | Keep on |
| ↳ Make sys-net disposable | **Off by default.** More private, since saved Wi-Fi network names aren't broadcast, but Wi-Fi passwords are forgotten at each start. | Keep off |
| ↳ Preload disposables | **On by default if there's enough memory.** Keeps disposables ready in the background for a faster start. | Keep the default |
| **Create default app qubes** (personal, work, untrusted, vault) | Only suggestions. Delete them or make your own later. | Yes |
| **Use a qube to hold all USB controllers** (sys-usb) | A separate qube holds the USB controllers, plus devices such as Bluetooth adapters and built-in cameras. | Yes, after checking the keyboard ([below](#if-your-keyboard-is-usb)) |
| ↳ Use sys-net for both networking and USB | For network access through a USB modem or USB Wi-Fi adapter | Only if needed |
| ↳ Automatically accept USB mice | **Discouraged; off by default.** Without it, you confirm each new mouse in dom0, so a malicious device posing as a mouse does nothing until you accept it. | Keep off |
| ↳ Automatically accept USB keyboard | **Discouraged if you have a non-USB keyboard.** Mostly for desktops with only USB keyboards; laptop keyboards are usually PS/2 internally. | Off, unless a desktop has only USB keyboards |
| **Create Whonix qubes** (sys-whonix, anon-whonix) | For using Tor through Whonix | Decide with the threats question ([1.10](#110-questions-for-the-team)). Not yet known: whether Whonix can be added later. |
| ↳ Update over Tor | dom0 and template updates go through Tor, which "can take a very long time" | Off |
| Use custom storage pool (advanced) | Custom LVM pool and volume group names, for example to dual-boot two Qubes releases | No |
| Do not configure anything (advanced) | For very advanced users: you set everything up by hand | No |

After pressing Done and waiting, you get the login screen.

#### If your keyboard is USB

> [!WARNING]
> **You can lock yourself out.** When sys-usb is created, it takes the USB controllers, hidden from dom0 from early boot. If your only keyboard is on one of them, you can't type your disk passphrase or log in.

```mermaid
flowchart TD
    q1{"Is the keyboard USB?<br/>Check with lsusb"}
    q1 -- "No: PS/2, as on most laptops" --> a1["Keep sys-usb.<br/>Leave auto-accept<br/>for USB keyboards off."]
    q1 -- "Yes" --> q2{"More than one<br/>USB controller?"}
    q2 -- "Yes: common on desktops" --> a2["Dedicate one controller to keyboard and mouse<br/>and keep it in dom0, then create sys-usb"]
    q2 -- "No" --> a3["The installer won't create sys-usb.<br/>After installing, update dom0, then run<br/>sudo qubesctl state.sls<br/>qvm.usb-keyboard"]
```

**Only a USB keyboard and one USB controller.** The installer won't create sys-usb for you. After installing, update dom0, then run:

```bash
sudo qubesctl state.sls qvm.usb-keyboard
```

This creates sys-usb and lets your USB keyboard reach dom0. The cost: dom0 is exposed to USB devices while you type the disk passphrase. Only input devices are initialized at that stage, but the docs advise unplugging other USB devices during boot.

**Several USB controllers.** Dedicate one controller to the keyboard and mouse, and keep it in dom0, limited to input devices:

1. Find the controller's ID (its BDF, or PCI address).
2. Add `rd.qubes.dom0_usb=<BDF>` and `usbcore.authorized_default=0` to `GRUB_CMDLINE_LINUX` in `/etc/default/grub`.
3. Run `grub2-mkconfig -o /boot/grub2/grub.cfg` and reboot.
4. Create sys-usb as normal.

You can also do this at the end of installation: switch to tty2, run `chroot /mnt/sysimage`, and make the changes there. Initial Setup then creates sys-usb even with a USB keyboard, as long as the keyboard is on the dedicated controller. ⚠️ The docs label this procedure "Qubes 4.1".

**Already locked out?** Stop sys-usb from starting automatically, or remove the controllers from it. To give the controllers back to dom0, remove `rd.qubes.hide_all_usb` from the kernel command line; do this only with USB devices you trust. A PS/2 keyboard also works for the passphrase.

> [!CAUTION]
> **A qube that holds your keyboard effectively controls the whole system,** and can record everything you type, including your screen-lock password. If only the mouse is on a USB qube, lock the screen every time you step away. If the keyboard is on one too, a password alone doesn't protect the screen lock; the docs suggest adding a second factor, such as a YubiKey, another hardware token or a one-time password.

<sub>📄 **Sources:** Installation guide: [first boot](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#first-boot), [Initial Setup](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#initial-setup) · [USB qubes: USB keyboards](https://doc.qubes-os.org/en/latest/user/advanced-topics/usb-qubes.html#usb-keyboards) · [Device handling security: USB](https://doc.qubes-os.org/en/latest/user/security-in-qubes/device-handling-security.html#usb-security) · [USB troubleshooting: keyboard after creating sys-usb](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html#can-t-use-keyboard-or-mouse-after-creating-sys-usb) · [How to update](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html) · [FAQ: Load Kernel Modules](https://doc.qubes-os.org/en/latest/introduction/faq.html#i-see-a-failed-to-start-load-kernel-modules-message-on-boot)</sub>

### 3.9 Right after installing

- [ ] **Update everything at once.** The 4.3 release notes "strongly recommend" it, to get all bug fixes.
  - Open the **Qubes Update** tool from its tray icon, or from the App Menu under Qubes Tools, and update everything marked YES and MAYBE.
  - Restart dom0 after any Xen or kernel update, and after `microcode_ctl` updates on Intel or `linux-firmware` updates on AMD.
  - After a template update, shut the template down, then restart the qubes based on it; the updater tries to do this for you.
  - Also restart whatever a security bulletin tells you to.
- [ ] **Subscribe to [qubes-announce](https://doc.qubes-os.org/en/latest/introduction/support.html#qubes-announce).** It carries the security bulletins, and some of them need action beyond updating. Follow the [Qubes News feed](https://www.qubes-os.org/feed.xml) for canaries, XSA summaries, template releases and end-of-life notices.
- [ ] **Set up backups** with the [Qubes backup tool](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-back-up-restore-and-migrate.html) ([4.7](#47-backups-and-migration)).
- [ ] **Update the firmware.** In a dom0 terminal:

  ```bash
  sudo qubes-dom0-update fwupd-qubes-dom0
  sudo qubes-fwupdmgr get-devices
  sudo qubes-fwupdmgr refresh
  sudo qubes-fwupdmgr update
  ```

  - If `get-devices` warns `UEFI capsule updates not available or enabled`, enable UEFI firmware updates in the BIOS; the setting is sometimes called "Windows UEFI Firmware Update".
  - Keep the computer on mains power while it updates.
  - If your computer doesn't support fwupd, follow the maker's instructions, and verify that the update is authentic.
  - On AMD client systems, firmware updates are the *only* way to get microcode fixes.
- [ ] **Optionally, submit a hardware compatibility report.** In dom0, run `qubes-hcl-report <qube>`, then paste the contents of the `.yml` file into an email to the qubes-users mailing list. The `-s` option adds support files, which can include serial numbers; don't post those publicly if that matters to you.
- [ ] **Stay on supported releases.** Qubes and template releases reach end of life, so upgrade before they do ([2.10](#210-releases-and-support)). dom0's Fedora release is the exception.

**Getting help:** start with the documentation and the troubleshooting pages ([5.1](#51-troubleshooting-install-and-boot)), then the forum and the mailing lists. The docs ask you not to email individual Qubes team members.

<sub>📄 **Sources:** Installation guide: [next steps](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#next-steps), [getting help](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#getting-help) · How to update: [restarting](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html#restarting-after-updating), [microcode](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html#microcode-updates), [firmware](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html#firmware-updates) · [How to use the HCL](https://doc.qubes-os.org/en/latest/user/hardware/how-to-use-the-hcl.html#generating-and-submitting-new-reports) · [R4.3 release notes: known issues](https://doc.qubes-os.org/en/latest/developer/releases/4_3/release-notes.html#known-issues)</sub>

### 3.10 Boot security in depth

**What disk encryption doesn't cover.** LUKS/dm-crypt encrypts everything except `/boot`.

> 💭 **Analysis.** `/boot` holds what has to run before the disk is unlocked: GRUB, Xen, the dom0 kernel and the initramfs. Someone with brief physical access could tamper with them to capture your passphrase the next time you type it. This is called an "evil maid" attack, and disk encryption alone can't detect it.

**Secure Boot isn't supported.** Xen's UEFI support is "very basic"; the Qubes team doesn't sign the binaries involved (`shim.efi`, `xen.efi`, the kernel and the initramfs); and Secure Boot hasn't been tested with Qubes. The FAQ also argues that relying on UEFI integrity isn't the best design, and points to **Heads** instead: a non-UEFI secure-boot scheme with very good support for Qubes.

**Anti Evil Maid (AEM)** targets exactly the attack above. 💭 From the linked background article: it uses the TPM to reveal a secret at boot only if the measured boot code is unchanged, so you can tell when someone has tampered with it.

| | |
|---|---|
| **Requires** | A TPM 1.2 interface and a working Intel TXT engine. It won't work if parts of the Intel Management Engine were removed with me_cleaner, as is sometimes done when installing coreboot. 💭 TXT is an Intel technology, so the current package is Intel-only. |
| **Install** | `sudo qubes-dom0-update anti-evil-maid`, then follow the [qubes-antievilmaid README](https://github.com/QubesOS/qubes-antievilmaid) |
| **Trade-off** | By default, AEM needs a USB drive attached directly to dom0, which the security guidelines otherwise forbid. Installing AEM to an internal disk instead has significant security implications of its own. |
| **The docs' example** | A frequent traveller with sensitive data may judge an evil maid the bigger risk, and use AEM. A home user may judge a malicious USB drive the bigger risk, and never attach USB storage to dom0. |
| **Known issues** | USB 3.0 isn't supported, and AEM doesn't work with an SSD cache. |
| **Maintenance** | After certain updates you must "reseal" AEM; security bulletins often say when. |

**Open firmware.** Certified hardware must run open-source boot firmware such as coreboot. For other computers, the installation-security page mentions users who turn to coreboot, Heads or Skulls. These address the firmware layer, which an operating system can't fix after the fact.

<sub>📄 **Sources:** [FAQ: Secure Boot](https://doc.qubes-os.org/en/latest/introduction/faq.html#is-secure-boot-supported) · [Anti Evil Maid](https://doc.qubes-os.org/en/latest/user/security-in-qubes/anti-evil-maid.html) · [How to update: AEM resealing](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html#aem-resealing-after-updating) · [Installation security: trusting your hardware](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/install-security.html#trusting-your-hardware) · [Installation guide: installation destination](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#installation-destination)</sub>

### 3.11 Dual booting

The FAQ says you shouldn't install Qubes alongside another operating system, because it's a security risk. If you understand and accept the risk, a [community multibooting guide](https://forum.qubes-os.org/t/18988) starts by explaining it.

> 💭 **Analysis.** The other operating system runs with full control of the same hardware. It can reach Qubes' unencrypted `/boot` and the firmware, which undercuts the protections in 3.10. A separate computer is the cleanest way to try Qubes. An external drive keeps your main disk untouched, but the same concern applies if that computer also runs another operating system.

<sub>📄 **Sources:** [FAQ: dual-boot and multi-boot](https://doc.qubes-os.org/en/latest/introduction/faq.html#can-i-install-qubes-os-together-with-other-operating-system-dual-boot-multi-boot)</sub>

### 3.12 Installation checklist

**Before install day**

- [ ] The CPU has VT-x + EPT or AMD-V + RVI, and VT-d or AMD-Vi; the chipset supports VT-d
- [ ] At least 6 GB of RAM and 32 GB free (16 GB and a fast 128 GB SSD recommended)
- [ ] You know whether your keyboard is USB or PS/2 (`lsusb`), and how many USB controllers you have
- [ ] Everything on the target disk and the USB drive is backed up
- [ ] A USB drive of 16 GB or more, ideally with a write-protect switch
- [ ] The master key fingerprint is confirmed from several independent sources
- [ ] `gpg` says `Good signature from "Qubes OS Release 4.3 Signing Key"` for the ISO
- [ ] The ISO is written to the whole device, with `dd` or with Rufus in DD mode
- [ ] Your Initial Setup choices are made: sys-usb, USB keyboard, disposable sys-net, Whonix

**Install day**

- [ ] Firmware: VT-x/AMD-V on, VT-d/AMD-Vi on, Secure Boot off, USB drive first in the boot order
- [ ] A strong disk passphrase you won't forget (it can't be recovered), and a strong user password
- [ ] Unneeded USB devices unplugged before the first reboot

**Right after**

- [ ] Everything updated, with the restarts it asks for
- [ ] Subscribed to qubes-announce
- [ ] Backups set up

<sub>[↑ Back to contents](#contents)</sub>

---

## Part IV: Daily use (to study next)

> [!NOTE]
> We haven't studied these topics yet. Each one lists what we already know from the pages we read, what we still need to find out, and the pages to read next. The reading sizes come from the [docs index](docs-index/README.md).

| Topic | Status | 💭 Priority | To read |
|---|---|---|---|
| [4.1 Updating](#41-updating) | 🟡 | Must, before the pilot | ~3,400 words · 17 min |
| [4.2 Installing software](#42-installing-software) | 🟡 | Must, before the pilot | ~4,700 words · 23 min |
| [4.3 Organizing your qubes](#43-organizing-your-qubes) | 🟡 | Must, before the pilot | ~5,600 words · 28 min |
| [4.4 Disposables and moving data](#44-disposables-and-moving-data) | 🟡 | Must, before the pilot | ~5,100 words · 26 min |
| [4.5 Devices](#45-devices) | 🟡 | Must, before the pilot | ~6,900 words · 34 min |
| [4.6 Networking, firewall and VPNs](#46-networking-firewall-and-vpns) | 🟡 | Should, during the pilot | ~4,300 words · 22 min |
| [4.7 Backups and migration](#47-backups-and-migration) | ⬜ | Must, before the pilot | ~2,900 words · 14 min |
| [4.8 Templates and other systems](#48-templates-and-other-systems) | 🟡 | Should, during the pilot | ~13,200 words · 66 min |
| [4.9 Security tools](#49-security-tools) | ⬜ | Later | ~8,700 words · 44 min |
| [4.10 Privacy with Whonix](#410-privacy-with-whonix) | ⬜ | Later | Whonix's own docs |
| [4.11 Automation, policies and administration](#411-automation-policies-and-administration) | ⬜ | Later | ~9,500 words · 48 min |
| [4.12 Upgrading to a new release](#412-upgrading-to-a-new-release) | ⬜ | Later | ~1,300 words · 6 min |
| [4.13 Desktop and hardware quirks](#413-desktop-and-hardware-quirks) | 🟡 | Should, during the pilot | ~4,000 words · 20 min |

<sub>Reading times assume about 200 words a minute. The "must" topics add up to about 29,000 words, roughly two and a half hours.</sub>

### 4.1 Updating

**What we know**
- Updates go through the **Qubes Update** tool (tray icon, or App Menu → Qubes Tools). Restart dom0 after Xen, kernel or microcode updates, and restart qubes after their template updates ([3.9](#39-right-after-installing)).
- Updating over Tor "can take a very long time".
- The command-line equivalents are `qubes-dom0-update` for dom0 and `qubes-vm-update` for templates. The docs advise against updating with `dnf update` or `apt update` directly, since these "bypass built-in Qubes OS update security measures"; installing packages that way is fine.
- QSB-122 (2026) asked command-line users to update dom0 first and the templates after it. The Qubes Update tool "automatically handles updating in the correct order".

**What to find out**
- How does dom0 get updates without a network connection?
- What does a MAYBE in the updater mean, and when is it safe to skip?
- Can updates be scheduled, and how long does a typical round take?

**Read next:** [How to update](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html) · [Update troubleshooting](https://doc.qubes-os.org/en/latest/user/troubleshooting/update-troubleshooting.html) · [Updating Debian and Whonix](https://doc.qubes-os.org/en/latest/user/troubleshooting/debian-and-whonix-update-troubleshooting.html) · [Dom0 secure updates](https://doc.qubes-os.org/en/latest/developer/services/dom0-secure-updates.html)

### 4.2 Installing software

**What we know**
- Install software in the template, not in the app qube, or it disappears at restart ([2.4](#24-templates-where-software-lives)).
- Never run user apps in dom0.
- New apps must reach the App Menu; `qubes.SyncAppMenus`, which does that, is on the list of security-critical components.

**What to find out**
- How to install from the distribution's repositories, third-party repositories, Flatpak or AppImage, and which is safest?
- How do new apps show up in the App Menu?
- How to keep a file or setting in an app qube outside `/home` (bind-dirs)?
- When, if ever, is installing software in dom0 needed?

**Read next:** [How to install software](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-install-software.html) · [Installing software in dom0](https://doc.qubes-os.org/en/latest/user/advanced-topics/how-to-install-software-in-dom0.html) · [Contributed packages](https://doc.qubes-os.org/en/latest/user/advanced-topics/installing-contributed-packages.html) · [bind-dirs](https://doc.qubes-os.org/en/latest/user/advanced-topics/bind-dirs.html)

### 4.3 Organizing your qubes

**What we know**
- Start with the default *work*, *personal*, *untrusted* and *vault* qubes, and add qubes when an activity doesn't fit. A typical user needs around five.
- The guide walks through the setups of several example users. Its recurring patterns: a password manager in an offline vault, data-only vaults separate from qubes that only run programs, and Split GPG for keys.
- Back up what can't be replaced. Templates and program-only qubes can be recreated, so keep notes of what you installed and configured in each template.

**What to find out**
- What layout fits each of our roles? One qube per client or project?
- Where does email live, and how are attachments opened?
- How many templates do we need?

**Read next:** [How to organize your qubes](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-organize-your-qubes.html)

### 4.4 Disposables and moving data

**What we know**
- The concepts and the clipboard and file-copy workflows ([2.5](#25-disposables), [2.7](#27-moving-data-between-qubes)).
- The FAQ says Qubes can open every attachment in its own disposable, and can sanitize PDFs and images "in a few clicks".

**What to find out**
- How to make links and attachments open in disposables by default?
- How to customize the disposable template (browser, extensions)?
- How do the PDF and image converters work?
- How to copy from dom0, for screenshots for example?

**Read next:** [How to use disposables](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-use-disposables.html) · [Disposable customization](https://doc.qubes-os.org/en/latest/user/advanced-topics/disposable-customization.html) · [How to copy from dom0](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-copy-from-dom0.html)

### 4.5 Devices

**What we know**
- sys-usb holds the USB controllers. The Devices widget attaches USB drives, cameras and other devices to qubes.
- New USB mice need your confirmation unless auto-accept is on; USB keyboards carry special risks ([3.8](#38-first-boot-and-initial-setup)).
- Qubes with PCI devices run in HVM mode. sys-usb may fail to start if a USB controller can't be reset ([5.1](#51-troubleshooting-install-and-boot)).

**What to find out**
- How to attach a USB drive to a qube safely, and detach it?
- Webcams, microphones, Bluetooth, printers, scanners?
- Security keys and smart cards ([4.9](#49-security-tools))?

**Read next:** [How to use devices](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-use-devices.html) · [Block storage](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-use-block-storage-devices.html) · [USB devices](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-use-usb-devices.html) · [PCI devices](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-use-pci-devices.html) · [Optical discs](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-use-optical-discs.html) · [USB qubes](https://doc.qubes-os.org/en/latest/user/advanced-topics/usb-qubes.html) · [Device handling security](https://doc.qubes-os.org/en/latest/user/security-in-qubes/device-handling-security.html)

### 4.6 Networking, firewall and VPNs

**What we know**
- The default path and per-qube firewall rules ([2.6](#26-networking)).
- Qubes doesn't support running network services such as a VPN, a local DNS server or an IPS directly in the qube that runs the firewall (usually sys-firewall). The firewall page instead shows a chain: `sys-net → sys-firewall-1 → network service qube → sys-firewall-2 → client qubes`.

**What to find out**
- How to set up a VPN qube with our provider?
- How to manage firewall rules in the GUI?
- How does Wi-Fi behave with a disposable sys-net?
- What do the docs say about data leaks?

**Read next:** [Firewall](https://doc.qubes-os.org/en/latest/user/security-in-qubes/firewall.html) · [Networking (developer docs)](https://doc.qubes-os.org/en/latest/developer/system/networking.html) · [Data leaks](https://doc.qubes-os.org/en/latest/user/security-in-qubes/data-leaks.html)

### 4.7 Backups and migration

**What we know**
- Qubes has its own backup system, which the docs describe as secure and easy, and they call regular backups "very important".
- No Qubes-specific tools are needed to read a backup: if no Qubes system is available, the emergency-restore page explains how to recover the data on any GNU/Linux system.

**What to find out**
- Where can backups go: a USB drive, another qube, a network share?
- How are backups encrypted and verified?
- How long do they take, and how do we test a restore?
- How do we migrate to a new computer?

**Read next:** [How to back up, restore and migrate](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-back-up-restore-and-migrate.html) · [Emergency restore (R4 or newer)](https://doc.qubes-os.org/en/latest/user/how-to-guides/backup-emergency-restore-v4.html) · [Volume backup and revert](https://doc.qubes-os.org/en/latest/user/advanced-topics/volume-backup-revert.html)

### 4.8 Templates and other systems

**What we know**
- Officially supported: Fedora 43 and 44, and Debian 13. Whonix is supported by its own project. Support ends when the distribution's release does ([2.10](#210-releases-and-support)).
- Guides exist for upgrading Fedora and Debian templates in place, and for minimal templates.
- Windows qubes are possible with Qubes Windows Tools, which 4.3 reintroduced. Standalones and HVMs can run other systems.

**What to find out**
- Which template for which use? Should service qubes use minimal templates?
- Separate templates for different trust levels ([2.4](#24-templates-where-software-lives))?
- How much work is a template upgrade?
- Is a Windows qube practical for our Windows-only software, and what about licensing?

**Read next:** [Templates](https://doc.qubes-os.org/en/latest/user/templates/templates.html) · [Fedora](https://doc.qubes-os.org/en/latest/user/templates/fedora/fedora.html) and its [upgrade guide](https://doc.qubes-os.org/en/latest/user/templates/fedora/fedora-upgrade.html) · [Debian](https://doc.qubes-os.org/en/latest/user/templates/debian/debian.html) and its [upgrade guide](https://doc.qubes-os.org/en/latest/user/templates/debian/debian-upgrade.html) · [Minimal templates](https://doc.qubes-os.org/en/latest/user/templates/minimal-templates.html) · [Reinstalling a template](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-reinstall-a-template.html) · [Windows qubes](https://doc.qubes-os.org/en/latest/user/templates/windows/index.html) · [Installing Windows qubes](https://doc.qubes-os.org/en/latest/user/templates/windows/qubes-windows.html) · [Standalones and HVMs](https://doc.qubes-os.org/en/latest/user/advanced-topics/standalones-and-hvms.html)

### 4.9 Security tools

**What we know**
- **Split GPG** keeps private keys in a separate, network-isolated qube. Other qubes can ask it to sign or decrypt, but never get the keys.
- **The CTAP proxy** lets you use two-factor authentication devices without exposing the browser to the full USB stack.
- Split GPG comes in two versions with separate packages: the original Split GPG and Split GPG-2. In 2026, bulletins fixed flaws in Split GPG-2 (QSB-124, which didn't affect the original) and in the CTAP proxy (QSB-120) ([1.5](#15-security-record)).
- The docs also cover multi-factor login and passwordless root access inside qubes.

**What to find out**
- Do our GPG and SSH keys belong in a split setup, and with which version of Split GPG?
- Can we use security keys for web logins?
- Should the screen lock get a second factor ([3.8](#38-first-boot-and-initial-setup))?

**Read next:** [Split GPG](https://doc.qubes-os.org/en/latest/user/security-in-qubes/split-gpg.html) · [Split GPG-2](https://doc.qubes-os.org/en/latest/user/security-in-qubes/split-gpg-2.html) · [CTAP proxy](https://doc.qubes-os.org/en/latest/user/security-in-qubes/ctap-proxy.html) · [Multi-factor login](https://doc.qubes-os.org/en/latest/user/security-in-qubes/mfa.html) · [Passwordless root](https://doc.qubes-os.org/en/latest/user/security-in-qubes/vm-sudo.html)

### 4.10 Privacy with Whonix

**What we know**
- Qubes' privacy comes from its Whonix integration, not from other qubes, disposables included ([1.4](#14-what-it-does-not-protect-you-from)).
- Initial Setup can create sys-whonix and anon-whonix, and can send all updates through Tor.
- The Whonix Project supports the Whonix templates under its own policy.

**What to find out**
- Do we need Tor at all ([1.10](#110-questions-for-the-team))?
- Can Whonix be added after installation?

**Read next:** [Whonix for Qubes](https://www.whonix.org/wiki/Qubes) (Whonix's own docs) · [Whonix for privacy and anonymity](https://forum.qubes-os.org/t/whonix-for-privacy-anonymity/19014) (forum) · [FAQ: privacy](https://doc.qubes-os.org/en/latest/introduction/faq.html#how-does-qubes-os-provide-privacy)

### 4.11 Automation, policies and administration

**What we know**
- Salt is supported natively, through a dedicated management qube. The unofficial ansible-qubes toolkit hasn't been reviewed by the Qubes team, and letting it manage dom0 "may be a security risk".
- Qubes 4.3 lists "Support for Ansible" among its new experimental features. ⚠️ The FAQ doesn't mention it yet.
- Policies in `/etc/qubes/policy.d` decide which qubes may do what to each other ([2.7](#27-moving-data-between-qubes)).
- Every task can be done on the command line. Qubes has one user per computer.

**What to find out**
- Can we provision a standard setup with Salt? How mature is the new Ansible support?
- How do we manage several computers?
- How do policies and qrexec work in practice?

**Read next:** [Salt](https://doc.qubes-os.org/en/latest/user/advanced-topics/salt.html) · [How to edit a policy](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-edit-a-policy.html) · [RPC policies](https://doc.qubes-os.org/en/latest/user/advanced-topics/rpc-policy.html) · [How to enable a service](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-enable-a-service.html) · [Qrexec](https://doc.qubes-os.org/en/latest/developer/services/qrexec.html) · [Admin API](https://doc.qubes-os.org/en/latest/developer/services/admin-api.html) · [FAQ: automation](https://doc.qubes-os.org/en/latest/introduction/faq.html#is-there-a-way-to-automate-tasks-for-continuous-integration-or-devops)

### 4.12 Upgrading to a new release

**What we know**
- Each release is supported for six months after the next one comes out ([2.10](#210-releases-and-support)).
- There is an upgrade guide for each release, and a page on testing new releases and updates.

**What to find out**
- Upgrade in place, or reinstall and restore from backup?
- How long does it take, and what breaks?

**Read next:** [Upgrade from 4.2 to 4.3](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/upgrade/4_3.html) · [Testing new releases and updates](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/testing.html)

### 4.13 Desktop and hardware quirks

**What we know**
- No GPU acceleration ([1.6](#16-what-it-costs)). Nvidia graphics may need troubleshooting. Newer hardware may need `kernel-latest` ([5.1](#51-troubleshooting-install-and-boot)).
- Virtual desktops give no security isolation. KDE, i3 and AwesomeWM are alternatives to Xfce.

**What to find out**
- Does suspend and resume work reliably on our hardware?
- Multiple monitors, video playback, audio and microphone, fullscreen apps?

**Read next:** [Suspend/resume troubleshooting](https://doc.qubes-os.org/en/latest/user/troubleshooting/resume-suspend-troubleshooting.html) · [GUI troubleshooting](https://doc.qubes-os.org/en/latest/user/troubleshooting/gui-troubleshooting.html) · [Hardware troubleshooting](https://doc.qubes-os.org/en/latest/user/troubleshooting/hardware-troubleshooting.html) · [Media troubleshooting](https://doc.qubes-os.org/en/latest/user/troubleshooting/media-troubleshooting.html) · [Fullscreen mode](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-enter-fullscreen-mode.html) · [GUI configuration](https://doc.qubes-os.org/en/latest/user/advanced-topics/gui-configuration.html) · [Managing qube kernels](https://doc.qubes-os.org/en/latest/user/advanced-topics/managing-vm-kernels.html) · [FAQ: video files](https://doc.qubes-os.org/en/latest/introduction/faq.html#how-do-i-play-video-files)

<sub>[↑ Back to contents](#contents)</sub>

---

## Part V: Reference

[Troubleshooting](#51-troubleshooting-install-and-boot) · [Doc inconsistencies](#52-known-doc-inconsistencies) · [Glossary](#53-glossary) · [Study coverage](#54-study-coverage) · [Fact-check log](#55-fact-check-log) · [Sources](#56-sources)

### 5.1 Troubleshooting install and boot

**Rescue mode,** which several fixes below use: boot the installer, choose "Rescue a Qubes OS system", then press `3` for a shell.

| Symptom | What the docs suggest | Page |
|---|---|---|
| No boot screen; the installed OS loads instead | Fix the boot order. With Windows 10, you may need its advanced reboot. | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#boot-screen-does-not-appear-system-does-not-detect-your-installation-medium) |
| The installer drive misbehaves | Try another drive, verify the ISO, rewrite the drive with another tool | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#trouble-installing-from-usb-stick) |
| `dracut-initqueue timeout` | Rewrite the drive: `sudo dd if=Qubes-RX-x86_64.iso of=/dev/sdY status=progress bs=1048576 && sync` | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#warning-dracut-initqueue-timeout-starting-timeout-scripts-during-installation) |
| Black screen when booting from USB | Some laptops can't boot from USB devices over 8 GB. The docs add that a computer with this limit may be too old to run Qubes. ⚠️ D3 | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#installation-from-usb-stick-hangs-on-black-screen) |
| "Not asking for VNC…", "X startup failed", "Pane is dead" | Try both UEFI and legacy boot modes. With Nvidia, add `nouveau.modeset=0 rd.driver.blacklist=nouveau video=vesa:off` to the kernel line in the boot menu. | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#not-asking-for-vnc-because-we-don-t-have-a-network-x-startup-failed-aborting-installation-pane-is-dead-error-during-installation) |
| Freezes before the installer appears | With Nvidia, see the forum's Nvidia guide | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#installation-freezes-before-displaying-installer) |
| Freezes at "Setting up Networking" | A network card driver problem. Install the drivers offline, or disable the card in the BIOS while installing. Broadcom cards are notorious. | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#installation-freezes-at-setting-up-networking) |
| "Unsupported Hardware Detected" | Enable VT-d/AMD-Vi ([3.6](#36-firmware-settings-and-the-boot-menu)) | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#unsupported-hardware-detected-error) |
| "An unknown error has occurred" | Wipe the target drive or delete its partitions, then restart the installer | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#an-unknown-error-has-occurred-error-during-installation) |
| Crash or restart on the first boot after installing (some Dell systems) | Needs `efi=attr=uc`. ⚠️ D7: the documented edit may be outdated. | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#installation-completes-successfully-but-then-system-crash-restarts-on-next-boot) |
| The firmware doesn't see the installed disk | From rescue mode, mount the EFI partition at `/mnt/sysimage/boot/efi` and copy `EFI/qubes/grubx64.efi` to `EFI/BOOT/bootx64.efi` | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#boot-device-not-recognized-after-installing) |
| "Qubes" boot entry gone after a disk change or BIOS update | From rescue mode: `efibootmgr -v -c -u -L Qubes -l /EFI/qubes/grubx64.efi -d /dev/sda -p 1` (adjust the disk and partition number) | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#qubes-boot-option-is-missing-after-removing-attaching-a-disk-or-updating-the-bios) |
| GRUB option changes have no effect | `/boot/efi/EFI/qubes/grub.cfg` should be a small stub that loads `/boot/grub2/grub.cfg`. Reinstall it with `sudo qubes-dom0-update --action=reinstall grub2-common`, then run `grub2-mkconfig` again. | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#updating-grub-options-doesn-t-work) |
| Black screen after entering the disk passphrase | Add `efi=no-rs` in `xen.cfg`. ⚠️ D8: looks outdated. | [GUI](https://doc.qubes-os.org/en/latest/user/troubleshooting/gui-troubleshooting.html#post-installation-screen-goes-black-and-freezes-following-luks-decryption) |
| Newer hardware misbehaves, for example no audio | `sudo qubes-dom0-update kernel-latest`, reboot, then check with `uname -r` | [hardware](https://doc.qubes-os.org/en/latest/user/troubleshooting/hardware-troubleshooting.html#audio-doesn-t-work-troubleshooting-newer-hardware) |
| Wrong keyboard layout in dom0 | `localectl set-x11-keymap …` in dom0 | [hardware](https://doc.qubes-os.org/en/latest/user/troubleshooting/hardware-troubleshooting.html#keyboard-layout-settings-not-behaving-correctly) |
| Can't type the disk passphrase after creating sys-usb | See "If your keyboard is USB" in [3.8](#38-first-boot-and-initial-setup) | [USB](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html#can-t-use-keyboard-or-mouse-after-creating-sys-usb) |
| sys-usb won't start | A USB controller (often USB 3.0) can't be reset. Remove it from sys-usb, or disable USB 3.0 in the BIOS. The `no-strict-reset` option works but is a security risk. | [USB](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html#usb-vm-does-not-boot-after-creating-and-assigning-usb-controllers-to-it) |
| disp-sys-usb won't start | A PCI passthrough problem; see the PCI troubleshooting page | [USB](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html#disp-sys-usb-does-not-start) |

### 5.2 Known doc inconsistencies

We found these while reading. Treat the affected instructions with care, or check the forum before relying on them.

| ID | Where | What's wrong |
|---|---|---|
| D1 | Installation guide, boot menu | It lists "Install Qubes OS **4.2.1** using kernel-latest", a label left over from an older release. |
| D2 | Verifying signatures | One paragraph writes `Qubes-RX-86_64.iso`, missing the `x`; the real names end in `x86_64.iso`. |
| D3 | Installation and UEFI troubleshooting | For a black screen when booting from USB, they suggest a drive (or a FAT32 partition) smaller than 8 GB, but the 4.3.2 image is 8.46 GB and can't fit. The installation troubleshooting page also calls the image "over 4GB", which is outdated. |
| D4 | R4.3 release notes vs. supported releases | The release notes name Fedora 42 as the default template, while the supported-releases page now lists only Fedora 43 and 44. After installing, check that page and upgrade any template that's no longer listed. |
| D5 | USB keyboard setup | The manual steps edit `/etc/qubes-rpc/policy/qubes.InputKeyboard`, an old-style policy file. The glossary and the qrexec docs put policies in `/etc/qubes/policy.d/`, and the 4.2 upgrade tool converts old-style files. The `qubesctl state.sls qvm.usb-keyboard` route avoids editing by hand. |
| D6 | USB keyboard setup | The "USB keyboard on a separate USB controller" procedure is titled "Qubes 4.1", and `usbcore.authorized_default=0` is marked "Qubes 4.1 only". |
| D7 | UEFI troubleshooting, Dell fix | Its `sed` expects a `ucode=scan` line in `EFI/qubes/grub.cfg`, but the same page says that file should now be a stub that loads `/boot/grub2/grub.cfg`, so the `sed` may change nothing. |
| D8 | GUI troubleshooting, black-screen fix | It edits `EFI/qubes/xen.cfg`, and its example shows a 2018 kernel (`4.14.18-1.pvops.qubes`). Current UEFI installations boot through GRUB, and 4.3 ships Fedora's GRUB2. |
| D9 | "Unsupported Hardware" workaround | It's written for Qubes 4.0 and 4.1, and its step 3 says `grub-mkconfig` where dom0 uses `grub2-mkconfig`. |
| D10 | Installation troubleshooting, Nvidia | One boot-option example ends with `--- intitrd.img` instead of `initrd.img`. |
| D11 | Installation troubleshooting | Some entries still refer to Qubes 4.0. |
| D12 | Getting started, user interface | It describes "the bar at the top of your screen in Qubes 4.2". |
| D13 | Getting started, adding qubes | It says to use "Create Qubes VM", which the 4.3 release notes say is retired in favour of "Create New Qube". The page's next line already uses Create New Qube. |
| D14 | Architecture | It lists USB sandboxing as a "currently experimental feature", while the getting-started page lists sys-usb among the qubes set up at first boot. |
| D15 | FAQ, automation | It names Salt as the native tool and points to the unofficial ansible-qubes toolkit, while the 4.3 release notes list "Support for Ansible" as a new experimental feature. |

### 5.3 Glossary

| Term | Meaning |
|---|---|
| **Admin qube** | The qube that administers the system; dom0 in a default installation |
| **AEM** | Anti Evil Maid: detects tampering with the boot code, using a TPM ([3.10](#310-boot-security-in-depth)) |
| **App qube** | A qube that runs apps, based on a template; formerly AppVM |
| **Canary** | A signed, regular statement from the security team, for example that no warrants have been served ([1.5](#15-security-record)) |
| **Disposable** | A throwaway qube: a fresh file system at each start, deleted at shutdown; formerly DispVM |
| **Disposable template** | The app qube that disposables are based on |
| **dom0** | The first qube Xen starts. It runs the desktop and the admin tools, and has direct access to most hardware. |
| **domU** | Any other Xen domain, as opposed to dom0 |
| **EPT / RVI** | Intel's and AMD's second-level address translation: the CPU enforces memory isolation between qubes |
| **HCL** | Hardware Compatibility List: user-submitted reports on which computers run Qubes |
| **HVM** | A fully virtualized qube. Qubes uses it for qubes with PCI devices. |
| **Interface qube** | The qube that handles the display; dom0 by default; formerly GUI domain or GuiVM |
| **IOMMU (VT-d / AMD-Vi)** | Hardware that limits what each device can reach in memory, so that devices can be isolated in qubes |
| **LUKS** | The Linux disk encryption that Qubes uses for everything except `/boot` |
| **Management qube** | A qube used to automate the system's configuration with Salt |
| **Microcode** | Updatable low-level code inside the CPU; some CPU flaws can only be fixed by updating it |
| **Named disposable** | A disposable with a permanent name |
| **Net qube** | The service qube that gives a qube its network access, and the setting that names it; *None* means offline. Named `netvm` internally, as in `qvm-prefs` |
| **Policy** | A rule, in `/etc/qubes/policy.d`, that governs what qubes may do to each other |
| **PVH** | The Xen mode used for most qubes: those without PCI devices |
| **QMSK** | The Qubes Master Signing Key, at the root of the chain of trust ([3.4](#34-download-and-verify-the-iso)) |
| **Qrexec** | Qubes' system for communication and services between qubes, which policies govern |
| **QSB** | Qubes Security Bulletin ([1.5](#15-security-record)) |
| **Qube** | A secure compartment; today, a Xen virtual machine |
| **Service qube** | A qube that serves other qubes, such as sys-net, sys-firewall, sys-usb or sys-whonix |
| **Standalone** | A qube with its own root file system, not based on a template |
| **Stub domain** | A small helper VM that runs device emulation (QEMU) for an HVM, outside dom0 |
| **TCB** | Trusted computing base: the code whose compromise breaks the whole system ([2.9](#29-what-you-must-trust)) |
| **Template** | A qube that provides its root file system (its programs) to other qubes; formerly TemplateVM |
| **VT-x / AMD-V** | The CPU's hardware virtualization, which every qube needs |
| **Whonix** | A Tor-based system integrated into Qubes, maintained by the Whonix Project |
| **XSA** | Xen Security Advisory, published by the Xen project |

<sub>📄 **Sources:** [Glossary](https://doc.qubes-os.org/en/latest/user/reference/glossary.html), and the pages cited in each section</sub>

### 5.4 Study coverage

The docs have 192 pages (178 in the table of contents and 14 linked from other pages), about 187,000 words in all. We have read **20 pages in full and 11 in part**. The pages read in full hold about 11% of the docs' words.

| Area of the docs | Status | Pages studied |
|---|---|---|
| Introduction | 🟡 | ✅ [Introduction](https://doc.qubes-os.org/en/latest/introduction/intro.html), [Getting started](https://doc.qubes-os.org/en/latest/introduction/getting-started.html), [Statistics](https://doc.qubes-os.org/en/latest/introduction/statistics.html) · 🟡 [FAQ](https://doc.qubes-os.org/en/latest/introduction/faq.html), [Help and support](https://doc.qubes-os.org/en/latest/introduction/support.html) |
| Choosing your hardware | ✅ | [System requirements](https://doc.qubes-os.org/en/latest/user/hardware/system-requirements.html), [Certified hardware](https://doc.qubes-os.org/en/latest/user/hardware/certified-hardware/certified-hardware.html), [How to use the HCL](https://doc.qubes-os.org/en/latest/user/hardware/how-to-use-the-hcl.html). The pages of individual certified models aren't read. |
| Downloading, installing, upgrading | 🟡 | ✅ [Installation guide](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html), [Installation security](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/install-security.html), [Supported releases](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/supported-releases.html) · ⬜ upgrade guides, testing, mirrors |
| How-to guides | 🟡 | ✅ [Copy and paste text](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-copy-and-paste-text.html), [Copy and move files](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-copy-and-move-files.html) · 🟡 [How to update](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html), [How to organize your qubes](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-organize-your-qubes.html) |
| Templates | ⬜ | — |
| Troubleshooting | 🟡 | ✅ [Installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html), [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html) · 🟡 [GUI](https://doc.qubes-os.org/en/latest/user/troubleshooting/gui-troubleshooting.html), [hardware](https://doc.qubes-os.org/en/latest/user/troubleshooting/hardware-troubleshooting.html), [USB](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html) |
| Security in Qubes | 🟡 | ✅ [Anti Evil Maid](https://doc.qubes-os.org/en/latest/user/security-in-qubes/anti-evil-maid.html) · 🟡 [Device handling security](https://doc.qubes-os.org/en/latest/user/security-in-qubes/device-handling-security.html), [Firewall](https://doc.qubes-os.org/en/latest/user/security-in-qubes/firewall.html) |
| Advanced topics | 🟡 | 🟡 [USB qubes](https://doc.qubes-os.org/en/latest/user/advanced-topics/usb-qubes.html) |
| Reference | 🟡 | ✅ [Glossary](https://doc.qubes-os.org/en/latest/user/reference/glossary.html) · ⬜ [Command-line tools](https://doc.qubes-os.org/en/latest/user/reference/tools.html) |
| Project security | 🟡 | ✅ [Verifying signatures](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html), [Security pack](https://doc.qubes-os.org/en/latest/project-security/security-pack.html) · ⬜ [Security center](https://doc.qubes-os.org/en/latest/project-security/security.html) |
| Developer documentation | 🟡 | ✅ [Architecture](https://doc.qubes-os.org/en/latest/developer/system/architecture.html), [Security design goals](https://doc.qubes-os.org/en/latest/developer/system/security-design-goals.html), [Security-critical code](https://doc.qubes-os.org/en/latest/developer/system/security-critical-code.html) · 🟡 [R4.3 release notes](https://doc.qubes-os.org/en/latest/developer/releases/4_3/release-notes.html) |
| External (community) documentation | ⬜ | — |

Outside the docs, we also used the Qubes security pack (keys, digests, bulletins, canaries) and the website's download data ([5.6](#56-sources)).

### 5.5 Fact-check log

**Checked ourselves.** On 2026-12-08 and 2026-12-09, in a throwaway GnuPG keyring, using keys from the Qubes security pack:

| Item | Result |
|---|---|
| Master key (QMSK) fingerprint | `427F 11FD 0FAA 4B08 0123  F01C DDFA 1A3E 3687 9494`, matching the docs |
| Release key | `Qubes OS Release 4.3 Signing Key`, RSA 4096, created 2024-04-10, no expiry |
| Release key fingerprint | `F3FA 3F99 D628 1F7B 3A3E  5E87 1C3D 9B62 7F3F ADA4` |
| Master key signature on the release key | `sig!` (valid), made 2024-04-16 |
| `digests/Qubes-R4.3.2-x86_64.iso.DIGESTS` | Good signature from the 4.3 release key, made 2026-10-02 |
| SHA-256 of the 4.3.2 ISO, from that file | `13bc750b4635939acf68e37994c57e200e2a0035e6ad43fc917d239fdc726776` |
| Security pack tag `marmarek_sec_61a418d3` | Good signature from Marek Marczykowski-Górecki's security-pack key, which carries a valid (`sig!`) master key signature |
| Canary 049 (2026-12-03) | Good signatures from the security-pack keys of Marek Marczykowski-Górecki and Simon Gaiser; both keys carry a valid master key signature |
| Bulletin counts | 128 bulletin texts in the pack's `QSBs/` folder, from QSB-001 (2011) to QSB-128 (2026-12-05) ([1.5](#15-security-record)) |

> [!WARNING]
> **These values are not a trust anchor.** The keys and the docs both come from the Qubes project's GitHub repositories, so this shows only that they agree with each other, not that they are genuine. Authenticate the master key fingerprint yourself ([3.4, step 2](#step-2-authenticate-the-fingerprint)). The SHA-256 gives an extra check on your download (on Linux: `sha256sum Qubes-R4.3.2-x86_64.iso`); the signature check is the real verification.

**Second pass.** On 2026-12-09, a separate review re-checked about 290 claims in Parts I, II and IV and sections 5.2 to 5.4 against the source files of the docs and the security pack. It found one error (which version of Split GPG had a 2026 bulletin) and eight smaller issues, such as overstated wording and an undercount of the bulletins that require a restart. All are fixed in this version.

**The project's claims, which we report but haven't checked:** the size of the trusted computing base and of the GUI code in dom0 ([2.9](#29-what-you-must-trust)); the organizations and experts said to rely on Qubes ([1.8](#18-who-it-fits)); "tens of thousands" of users ([1.2](#12-what-qubes-os-is)); and that breaking out of Xen is "very unlikely" ([1.4](#14-what-it-does-not-protect-you-from)).

**Not checked:**

- The live user-statistics graph, which was unreachable from the environment where this research ran.
- The live docs site and website: we read their source repositories instead, at the commits listed in [5.6](#56-sources).
- Some defaults that the docs don't state, such as whether the installer creates sys-usb and the Whonix qubes by default.

### 5.6 Sources

**Snapshots used**

| Source | Version |
|---|---|
| Docs source, [QubesOS/qubes-doc](https://github.com/QubesOS/qubes-doc) | commit `a3a30a8` (2026-11-10). The site is built from it at [doc.qubes-os.org](https://doc.qubes-os.org/en/latest/). |
| Security pack, [QubesOS/qubes-secpack](https://github.com/QubesOS/qubes-secpack) | commit `61a418d` (2026-12-07), signed tag `marmarek_sec_61a418d3` |
| Website data, [QubesOS/qubesos.github.io](https://github.com/QubesOS/qubesos.github.io) | commit `f8abb90`: [`_data/downloads.yml`](https://github.com/QubesOS/qubesos.github.io/blob/master/_data/downloads.yml) |

**Docs pages used** (latest version, doc.qubes-os.org): the pages listed in [5.4](#54-study-coverage), cited section by section above.

**Community:** [recommended hardware](https://forum.qubes-os.org/t/5560) · [HCL](https://www.qubes-os.org/hcl/) · [multibooting guide](https://forum.qubes-os.org/t/18988) · [Qubes forum](https://forum.qubes-os.org/)

**Every page of the docs**, with its size and section headings: [docs index](docs-index/README.md) and [outline](docs-index/outline.md).

<sub>[↑ Back to contents](#contents)</sub>
