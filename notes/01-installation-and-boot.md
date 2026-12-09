# Qubes OS: installation, boot and installation security

These study notes cover what the official documentation says about getting Qubes OS onto a computer safely. They run from choosing hardware to the first update after installing. Written 2026-12-08 for **Qubes OS 4.3.2**.

**Sources.** Three sources, all from the Qubes project:

- The docs at [doc.qubes-os.org/en/latest](https://doc.qubes-os.org/en/latest/) (source commit `a3a30a8`, 2026-11-10).
- The website's download data (`qubesos.github.io` commit `f8abb90`, 2026-12-07).
- The Qubes security pack (`qubes-secpack` commit `61a418d`, 2026-12-07).

Each section ends with links to the pages it draws on. Text marked **My note** is my own explanation or inference, not something the docs say. For every docs page, see the [index](../docs-index/README.md).

## Contents

- [The path at a glance](#the-path-at-a-glance)
- [Current release](#current-release)
- [1. Hardware](#1-hardware)
- [2. Installation security: the threat model](#2-installation-security-the-threat-model)
- [3. Download and verify the ISO](#3-download-and-verify-the-iso)
- [4. Write the ISO to a USB drive](#4-write-the-iso-to-a-usb-drive)
- [5. Firmware settings and booting the installer](#5-firmware-settings-and-booting-the-installer)
- [6. The installer](#6-the-installer)
- [7. First boot and Initial Setup](#7-first-boot-and-initial-setup)
- [8. Right after installing](#8-right-after-installing)
- [9. Boot security in depth](#9-boot-security-in-depth)
- [10. Troubleshooting quick reference](#10-troubleshooting-quick-reference)
- [11. Dual booting](#11-dual-booting)
- [12. Out-of-date or inconsistent docs](#12-out-of-date-or-inconsistent-docs)
- [13. Pre-install checklist](#13-pre-install-checklist)
- [Sources](#sources)

## The path at a glance

1. **Check the hardware.** The CPU needs hardware virtualization and an IOMMU. 16 GB of RAM and a fast SSD with 128 GB free are recommended. ([§1](#1-hardware))
2. **Decide what you trust.** No operating system can protect hardware that is already compromised. The computer you verify the download on must be trustworthy too. ([§2](#2-installation-security-the-threat-model))
3. **Download and verify.** Get the ISO and its signature. Authenticate the Qubes Master Signing Key by its fingerprint. Then check the release key and the ISO signature. ([§3](#3-download-and-verify-the-iso))
4. **Write a USB drive** with `dd` on Linux or with Rufus in DD mode on Windows. ([§4](#4-write-the-iso-to-a-usb-drive))
5. **Set the firmware.** Turn on VT-x/AMD-V and VT-d/AMD-Vi, turn off Secure Boot, then boot from the USB drive. ([§5](#5-firmware-settings-and-booting-the-installer))
6. **Run the installer.** Pick the target disk, set a strong disk-encryption passphrase and create your user. ([§6](#6-the-installer))
7. **Initial Setup on first boot.** Choose templates and the default qubes, and decide how USB devices and keyboards are handled. ([§7](#7-first-boot-and-initial-setup))
8. **Update at once.** Then subscribe to security announcements and set up backups. ([§8](#8-right-after-installing))

## Current release

| | |
|---|---|
| Supported release | Qubes OS 4.3, supported since 2025-12-21 with no end date set yet. 4.3.2 is a patch release: 4.3 plus updates up to a point, not a separate release. 4.2 reached end of life on 2026-06-21. |
| dom0 and hypervisor | Fedora 41, Xen 4.19 |
| Supported templates | Fedora 43 and 44, Debian 13. Whonix has its own note on the supported-releases page. |
| Installer image | `Qubes-R4.3.2-x86_64.iso`, 7.9 GiB (8,459,569,152 bytes) |
| Verification files | `Qubes-R4.3.2-x86_64.iso.asc` (detached signature), `Qubes-R4.3.2-x86_64.iso.DIGESTS` (hashes), `qubes-release-4.3-signing-key.asc` (release key) |
| Download sources | ftp.qubes-os.org, mirrors.edge.kernel.org, ftp.halifax.rwth-aachen.de (plain HTTP), and a BitTorrent file |

Docs: [Supported releases](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/supported-releases.html) · [Qubes R4.3 release notes](https://doc.qubes-os.org/en/latest/developer/releases/4_3/release-notes.html) · [downloads page](https://www.qubes-os.org/downloads/) (its data is [`_data/downloads.yml`](https://github.com/QubesOS/qubesos.github.io/blob/master/_data/downloads.yml))

## 1. Hardware

### Requirements

| | Minimum | Recommended |
|---|---|---|
| CPU | 64-bit Intel or AMD with **VT-x + EPT** or **AMD-V + RVI**, and **VT-d** or **AMD-Vi** (IOMMU) | 64-bit Intel with VT-x + EPT and VT-d, recent enough to still get microcode updates |
| RAM | 6 GB | 16 GB |
| Storage | 32 GB free | 128 GB free; a fast SSD is strongly recommended |
| Graphics | — | Intel integrated graphics, strongly recommended. Nvidia may need a lot of troubleshooting. AMD Radeon is not formally tested but generally works, especially RX580 and earlier. |
| Keyboard | — | A non-USB keyboard, or more than one USB controller |
| TPM | — | A TPM with proper BIOS support, which Anti Evil Maid needs |

The docs say these requirements are "necessary, but not sufficient". A computer can meet all of them and still fail to run Qubes.

### What the CPU features do

- **VT-x / AMD-V: hardware virtualization.** Qubes runs qubes in Xen's PVH and HVM modes, and both need it. Without it, no qubes start in a default installation.
- **EPT / RVI: second-level address translation (SLAT).** The CPU enforces each qube's memory isolation in hardware. The certification page calls the move to this, away from paravirtualization, one of the most important security improvements in Qubes 4.0.
- **VT-d / AMD-Vi: the IOMMU.** It limits what each device can reach in memory through DMA.
  - Without it, any PCI device can read and write all memory.
  - An attacker who controls sys-net could then use a DMA attack to take over dom0, so separate network and USB qubes bring no real security benefit.
  - Qubes' other protections, such as GUI isolation, still work.
- **Chipset support.** VT-d also needs the chipset to support it. Check Intel CPUs on [ark.intel.com](https://ark.intel.com/), and check the chipset in the motherboard or system documentation.

### Intel or AMD?

The docs recommend Intel because of how each vendor ships **microcode** fixes. Some vulnerabilities can be fixed only by a microcode update.

- **Intel:** the operating system can load microcode updates, so the Qubes security team ships them with ordinary updates.
- **AMD client platforms** (as opposed to servers): microcode usually arrives only inside a firmware update.
  - That needs AMD to release the fix, then each computer maker to ship a BIOS/UEFI update.
  - Both steps have often been slow, and some makers never ship the update.

Qubes does run on AMD, but security support is limited by this. For the same reason, the docs recommend a CPU that still receives microcode updates. Intel publishes end-of-support dates, but its list seems to cover only processors that are already, or soon to be, out of support.

### Choosing a computer

- **[Certified hardware](https://doc.qubes-os.org/en/latest/user/hardware/certified-hardware/certified-hardware.html).** Tested by the Qubes developers for major release 4 and sold with Qubes preinstalled. There are 13 models:
  - Star Labs StarFighter, StarBook Horizon, StarBook
  - NovaCustom V54, V56 and NV41 Series
  - Nitrokey NitroPad V56, NitroPC Pro 2, NitroPC Pro, NitroPad T430, NitroPad X230
  - 3mdeb Dasharo FidelisGuard Z690
  - Insurgo PrivacyBeast X230

  Certification requires:
  - open-source boot firmware such as coreboot;
  - non-USB input (PS/2) or a USB controller used only for input;
  - no built-in USB microphone that can't be switched off physically.

  Certification covers the hardware configuration only. The project can't vouch for vendors, and can't control whether hardware is tampered with on its way to you.
- **[Community-recommended hardware](https://forum.qubes-os.org/t/5560).** A list kept by the community on the forum. It is an unofficial recommendation.
- **[Hardware Compatibility List (HCL)](https://www.qubes-os.org/hcl/).** Test reports submitted by users. The project calls it "neither recommended nor disrecommended", and most entries aren't verified.
  - Look for green HVM, IOMMU and TPM columns.
  - Check the CPU, chipset and motherboard data sheets before buying.

### Trying Qubes without touching your main disk

You can install Qubes onto an external USB drive or disk of at least 32 GiB; the docs say this "works very well".

- Use a fast USB 3.0 drive. It will still be slower than an internal SSD.
- You need two drives plugged in at once: one holds the installer, the other is the install target.
- The finished drive can then boot on other computers.
- See [§11](#11-dual-booting) about computers that also run another operating system.

**Don't install Qubes in a virtual machine.** Nested virtualization isn't supported. Qubes is itself a bare-metal hypervisor and needs to manage the hardware directly.

Docs: [System requirements](https://doc.qubes-os.org/en/latest/user/hardware/system-requirements.html) · [Certified hardware](https://doc.qubes-os.org/en/latest/user/hardware/certified-hardware/certified-hardware.html) · [How to use the HCL](https://doc.qubes-os.org/en/latest/user/hardware/how-to-use-the-hcl.html) · [Installation guide: hardware requirements](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#hardware-requirements) · FAQ: [without VT-x or VT-d?](https://doc.qubes-os.org/en/latest/introduction/faq.html#can-i-install-qubes-on-a-system-without-vt-x-amd-v-or-vt-d-amd-vi-amd-iommu), [why the IOMMU matters](https://doc.qubes-os.org/en/latest/introduction/faq.html#why-is-vt-d-amd-vi-amd-iommu-important), [in a VM?](https://doc.qubes-os.org/en/latest/introduction/faq.html#can-i-install-qubes-in-a-virtual-machine-e-g-on-vmware)

## 2. Installation security: the threat model

The docs raise four concerns about installing safely, plus one point in your favor.

**1. The hardware must already be trustworthy.**
- No operating system can help on compromised hardware: CPU, GPU, disks, motherboard, BIOS/UEFI or any firmware.
- Supply-chain attacks can be undetectable.
- Anti Evil Maid (see [§9](#9-boot-security-in-depth)) helps *maintain* trust in hardware, not *establish* it.
- Some users turn to open firmware: [coreboot](https://www.coreboot.org/), [Heads](https://osresearch.net/) or [Skulls](https://github.com/merge/skulls).

**2. The computer you verify on must be trustworthy too.**
- A compromised computer could claim that a malicious ISO has a good signature.
- To trust that computer, you would need another trusted computer, and so on. This is the classic "trusting trust" problem.
- So in the end each user decides whether to trust the file.
- In practice, the installation guide says to use "the most secure existing computer and OS you have" to download, verify and write the ISO.

**3. Distrust the infrastructure.** This is a core Qubes principle.
- Hosting providers, CDNs, DNS, package repositories, keyservers, email servers and qubes-os.org itself may be compromised. The docs say the site "will surely be compromised one day".
- Qubes doesn't try to make that infrastructure trustworthy. It relies on signatures you check yourself.
- Until you verify it, treat any downloaded file as possibly malicious.

**4. The installation medium matters.**

| | USB drive | Optical disc (dual-layer DVD or Blu-ray) |
|---|---|---|
| For | Works with a USB qube. Drives come in many sizes, so the ISO is easy to fit. | Can be truly read-only, so the image can't be altered after writing, and you can verify it on several computers. |
| Against | **Rewritable:** a compromised computer it's plugged into can alter the image later. **Untrustworthy firmware:** a drive can be malicious even when new, and a compromised computer can rewrite its firmware ("BadUSB"). Installing from such a drive can compromise a brand-new installation. | **Fixed capacity.** **Xen can't pass disc burning through to a qube.** From Qubes you can burn only with a USB optical drive or a SATA drive on a secondary SATA controller assigned to a qube. Burning from dom0 means copying an untrusted ISO into dom0, which breaks the security model. |

The docs' suggestion: a USB drive with non-rewritable (or at least cryptographically signed) firmware and a physical write-protect switch "might be the best option".

**In your favor: the installer is completely offline.** It doesn't even load network drivers, so nothing can leak or attack over the network during installation.

**What a signature proves.** A good signature proves **authenticity**: the Qubes release key made it. It also proves **integrity**: the file hasn't changed since it was signed. It doesn't prove the file is harmless; that rests on your decision to trust the Qubes project.

Docs: [Installation security](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/install-security.html) · [What signatures can and cannot prove](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#what-digital-signatures-can-and-cannot-prove) · FAQ: [distrust the infrastructure](https://doc.qubes-os.org/en/latest/introduction/faq.html#what-does-it-mean-to-distrust-the-infrastructure), [should I trust this website?](https://doc.qubes-os.org/en/latest/introduction/faq.html#should-i-trust-this-website) · [Installation guide: installation summary](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#installation-summary)

## 3. Download and verify the ISO

### What to download

From the [downloads page](https://www.qubes-os.org/downloads/), for 4.3.2:

- `Qubes-R4.3.2-x86_64.iso`: the installer image.
- `Qubes-R4.3.2-x86_64.iso.asc`: the detached signature. This is the file you verify against.
- `qubes-release-4.3-signing-key.asc`: the release signing key. It is also on the [Qubes keyserver](https://keys.qubes-os.org/keys/) and in the security pack.
- Optionally, `Qubes-R4.3.2-x86_64.iso.DIGESTS`: hash values.

If a download breaks off, resume it with `wget --continue`, use a download manager, or download through BitTorrent. **My note:** any mirror is fine, even plain HTTP, because the signature check doesn't depend on how the file reached you.

### The chain of trust

```text
Qubes Master Signing Key (QMSK)     kept on an air-gapped machine; never expires
        |  signs
        v
Qubes OS Release 4.3 Signing Key (RSK)
        |  signs
        v
Qubes-R4.3.2-x86_64.iso             signature: Qubes-R4.3.2-x86_64.iso.asc
```

You authenticate the QMSK yourself, once, by its fingerprint. GnuPG then checks everything below it.

### Step 0: install OpenPGP software

- **Linux:** GnuPG, run as `gpg2`. If `gpg2` doesn't exist, use `gpg`.
- **macOS:** GPG Suite.
- **Windows:** Gpg4win, run from `cmd.exe`.

### Step 1: import the Qubes Master Signing Key

Use any one of these:

```bash
# Fedora: from the distribution-gpg-keys package
sudo dnf install distribution-gpg-keys
gpg2 --import /usr/share/distribution-gpg-keys/qubes/*
```

```bash
# Fetch it from the Qubes keyserver
gpg2 --fetch-keys https://keys.qubes-os.org/keys/qubes-master-signing-key.asc
```

```bash
# Fetch it from a public keyserver
gpg2 --keyserver-options no-self-sigs-only,no-import-clean --keyserver hkp://keyserver.ubuntu.com --recv-keys 0x427F11FD0FAA4B080123F01CDDFA1A3E36879494
```

```bash
# Import a downloaded copy (from the security pack, the Qubes keyserver, or the mailing-list posts)
gpg2 --import qubes-master-signing-key.asc
```

On Debian, the key may already be in your keyring. Inside an existing Qubes system, every qube except dom0 has it at `/usr/share/qubes/qubes-master-key.asc`.

### Step 2: authenticate the fingerprint (the step that matters)

Anyone can create a key named "Qubes Master Signing Key" with the short ID `0x36879494`, so only the full 40-character fingerprint counts. Show it with:

```bash
gpg2 --fingerprint "Qubes Master Signing Key"
```

The docs give it as:

```text
427F 11FD 0FAA 4B08 0123  F01C DDFA 1A3E 3687 9494
```

Don't rely on any single source for it, including the docs site, even over HTTPS: the site could be compromised. Collect the fingerprint from several independent sources, in several ways. Check that every character matches, in the same order. Spaces, letter case and a `0x` prefix don't matter.

The docs suggest these sources:

- mailing-list posts, forums, social media and personal websites
- PDFs, photos and videos where it appears (talk slides, a conference recording, even a T-shirt)
- asking people to post it on mailing lists, forums and chat rooms
- old Qubes ISOs from different sources, which include the key
- repeating the checks over Tor, VPNs, other networks and other devices
- confirming it with people you know, by phone, message or in person

Once you're confident, keep your trusted copy of the fingerprint somewhere safe.

### Step 3: give the master key ultimate trust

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

### Step 4: import the release key and confirm the master key signed it

If you downloaded the key file:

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

Look for a line from `Qubes Master Signing Key` that starts with **`sig!`**. `sig!` means a valid signature, `sig-` a bad one, and `sig%` an error. Then `gpg2 -k "Qubes OS Release 4.3 Signing Key"` should show trust `[full]` or higher.

### Step 5: verify the ISO

Put the ISO and its `.asc` file in the same folder, go to that folder, and run:

```bash
gpg2 -v --verify Qubes-R4.3.2-x86_64.iso.asc Qubes-R4.3.2-x86_64.iso
```

You need this line: `Good signature from "Qubes OS Release 4.3 Signing Key"`. If it isn't there, don't install; see [When signature checks fail](#when-signature-checks-fail).

### Values I checked, for comparison only

On 2026-12-08 I imported the keys from the Qubes security pack into a throwaway keyring and checked them.

| Item | Result |
|---|---|
| QMSK fingerprint | `427F 11FD 0FAA 4B08 0123  F01C DDFA 1A3E 3687 9494`, matching the docs |
| Release key | `Qubes OS Release 4.3 Signing Key`, RSA 4096, created 2024-04-10, no expiry |
| Release key fingerprint | `F3FA 3F99 D628 1F7B 3A3E  5E87 1C3D 9B62 7F3F ADA4` |
| QMSK signature on the release key | `sig!` (valid), made 2024-04-16 |
| `digests/Qubes-R4.3.2-x86_64.iso.DIGESTS` in the security pack | Good signature from the 4.3 release key, made 2026-10-02 |
| SHA-256 of the 4.3.2 ISO, from that file | `13bc750b4635939acf68e37994c57e200e2a0035e6ad43fc917d239fdc726776` |
| Security pack tag `marmarek_sec_61a418d3` | Good signature from Marek Marczykowski-Górecki's security-pack key, which carries a valid (`sig!`) QMSK signature |

**These values are not a trust anchor.** The keys and the docs both come from the Qubes project's GitHub repositories, so this shows only that they agree with each other, not that they are genuine. Authenticate the master key fingerprint yourself, as in step 2.

The SHA-256 gives you an extra check on your download: on Linux, `sha256sum Qubes-R4.3.2-x86_64.iso`. The signature check in step 5 is the real verification.

### When signature checks fail

| Message | Meaning and fix |
|---|---|
| `Can't check signature: public key not found` | You don't have the release key. Do step 4. |
| `BAD signature from "Qubes OS Release X Signing Key"` | Wrong files, the wrong command, or a corrupt or incomplete download. Download the signature again from a different source, then the ISO if needed. |
| `WARNING: This key is not certified with a trusted signature!` | GnuPG can't trace the key to a trusted master key: it's missing, or its trust isn't set. Redo steps 1–3. |
| `no valid OpenPGP data found` | Wrong signature file, or arguments in the wrong order. The signature file goes first. |
| `X signature not checked due to a missing key` | Other people's signatures on the key. Harmless for verifying the ISO. |
| `No such file or directory`, `can't open signed data`, `file open error` | The files aren't in the current folder. |
| `bash: gpg2: command not found` | Install GnuPG, or use `gpg`. |

Docs: [Verifying signatures](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html) (sections: [OpenPGP software](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#openpgp-software), [master key](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#how-to-import-and-authenticate-the-qubes-master-signing-key), [release keys](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#how-to-import-and-authenticate-release-signing-keys), [ISO signatures](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#how-to-verify-detached-pgp-signatures-on-qubes-isos), [troubleshooting FAQ](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#troubleshooting-faq)) · [Qubes security pack](https://doc.qubes-os.org/en/latest/project-security/security-pack.html) · [Installation guide: copying the ISO](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#copying-the-iso-onto-the-installation-medium)

## 4. Write the ISO to a USB drive

**Drive size.** The 4.3.2 ISO is 8.46 GB (7.9 GiB), so it doesn't fit on an "8 GB" drive. **My note:** use 16 GB or larger. Writing the image erases everything on the drive.

### On Linux

```bash
sudo dd if=Qubes-R4.3.2-x86_64.iso of=/dev/sdY status=progress bs=1M conv=fsync
```

- Replace `/dev/sdY` with the USB drive.
- Write to the **whole device** (`/dev/sdc`), not to a partition (`/dev/sdc1`).
- Choosing the wrong device destroys its data, so back up first. **My note:** run `lsblk` before and after plugging the drive in to see which device it is.
- From inside Qubes, attach the whole device to the qube. It then appears as a device such as `/dev/xvdi`; don't write to a partition such as `/dev/xvdi1`.

### On Windows

Use [Rufus](https://rufus.ie/):

1. Select the Qubes ISO.
2. Press START.
3. When Rufus asks, choose **"Write in DD Image mode"**.

A drive written with Rufus can't use the "Test this media and install Qubes OS" boot option. Choose "Install Qubes OS" instead.

**If the installer won't boot or fails**, the troubleshooting page suggests rewriting the drive with another tool. `dd` is recommended; Rufus, balenaEtcher and GNOME Disks are the alternatives.

### Optional: re-verify the written drive (advanced)

A compromised computer could let your ISO check pass, then quietly alter the data while writing the drive. To rule that out:

1. Unplug the drive and flip its write-protect switch.
2. Move to a different computer, ideally an offline one that has never seen the ISO. If you can't, use a fresh offline VM with too little storage to hold the ISO.
3. Read back exactly as many bytes as the ISO has, and check them against the signature. That computer needs the release key (step 4 above):

```bash
dd if=/dev/sdX bs=1M count=8459569152 iflag=count_bytes | gpg -v --verify Qubes-R4.3.2-x86_64.iso.asc -
```

- `8459569152` is the size in bytes of the 4.3.2 ISO, from the downloads page. On the computer that has the ISO, `stat -c %s Qubes-R4.3.2-x86_64.iso` also prints it.
- The final `-` tells gpg to read the signed data from the pipe.
- Look for `Good signature`.
- **My note:** reading `/dev/sdX` usually needs root, so you may need `sudo dd …`. Leave `gpg` unprefixed so it uses your own keyring.

Docs: [Installation guide: Linux ISO to USB](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#linux-iso-to-usb), [Windows ISO to USB](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#windows-iso-to-usb) · [How to re-verify installation media after writing](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html#how-to-re-verify-installation-media-after-writing) · [Installation troubleshooting: USB stick](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#trouble-installing-from-usb-stick)

## 5. Firmware settings and booting the installer

1. **Enter the firmware setup.** With the computer off, plug in the USB drive. Press the power button, then press the setup key repeatedly. Common keys are Esc, Del and F10; if unsure, search for "*your model* BIOS key".
2. **Enable virtualization:**
   - Intel: **VT-x** and **VT-d**.
   - AMD: **AMD-V** and **AMD-Vi** (IOMMU).

   Without VT-d or AMD-Vi, Qubes can't enforce isolation of devices. **My note:** the setting names and menus vary by vendor; look under menus such as Advanced, CPU configuration, Chipset or Security.
3. **Disable Secure Boot** on UEFI computers. Qubes won't boot with it on; [§9](#9-boot-security-in-depth) explains why.
4. **Boot from the USB drive.** Put it first in the boot order, or pick it from the one-time boot menu. If Windows 10 is installed, you may need its "advanced reboot" to change the boot order.
5. **Save and reboot.**

### The boot menu

Move with the arrow keys. Press Tab to see a menu entry's boot options.

| Entry | When to use it |
|---|---|
| Install Qubes OS | A normal install. Use this with a drive written by Rufus. |
| **Test this media and install Qubes OS** | **Recommended.** Checks the installer drive first. |
| Troubleshooting - verbose boot | Shows boot messages, for diagnosing failures |
| Rescue a Qubes OS system | Repairs an existing installation. Several UEFI fixes start here. |
| Install Qubes OS … using kernel-latest | For hardware too new for the default kernel. Less well tested. |

The docs label the last entry "Install Qubes OS 4.2.1 using kernel-latest". The version number is left over from an older release.

### The compatibility check

The installer loads Xen first, and you choose a language. It then checks whether the IOMMU is active. If it isn't, you see: *"Unsupported Hardware Detected. Missing features: IOMMU/VT-d/AMD-Vi, Interrupt Remapping."*

- Usually VT-d or AMD-Vi is just switched off in the firmware. Go back and turn it on.
- If the hardware really lacks it, Qubes still installs, but you lose strict isolation of network and USB hardware.
- The docs give a workaround, written for Qubes 4.1, for when sys-net and sys-usb then fail to start: switch them to PV mode and add `qubes.enable_insecure_pv_passthrough` to the kernel command line. This lets those two qubes take over the whole system.

If you reach the installer's graphical screen and pass this check, the docs say Qubes "is likely to work on your system".

Docs: [Installation guide: getting to the boot screen](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#getting-to-the-boot-screen), [installer home screen](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#the-installer-home-screen) · [Installation troubleshooting: "Unsupported Hardware Detected"](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#unsupported-hardware-detected-error)

## 6. The installer

Qubes uses Anaconda, the same installer as Fedora.

1. **Language**, then the compatibility check above.
2. **Installation Summary.** The only required choice is the target disk.
3. **Localization.** Add keyboard layouts and languages, and set the time and date. **My note:** you type your encryption passphrase with this layout, so make sure it matches your physical keyboard. The docs make the same point when you set the passphrase.
4. **Installation Destination.**
   - Choose an internal or external drive with **at least 32 GiB** free. It can't be the installer drive itself.
   - Choosing the wrong disk can destroy its data, so back up first.
   - If you see "An unknown error has occurred" on a drive that already holds data, wipe the drive or delete its partitions, then restart the installer.
   - Qubes encrypts everything except `/boot` with LUKS/dm-crypt.
   - After you press Done, you set the **disk encryption passphrase**. Make it complex. **It can't be recovered if you forget it.**
5. **User Creation.**
   - Qubes is single-user: you create one local, offline account in dom0.
   - It has full administrator rights and a password, which should also be complex.
   - The root account stays disabled.
6. **Begin Installation.** Wait for it to finish, then **Reboot System**. Before rebooting:
   - Remove the installer drive, or it boots again.
   - Unplug USB devices you don't need, such as security keys or a spare mouse or keyboard. Keep a USB keyboard or mouse plugged in if it's your only one.

   Leftover devices matter: setup may then let USB input control dom0 so they keep working, which lowers security.

Docs: [Installation guide: installation](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#installation) ([destination](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#installation-destination), [user account](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#create-your-user-account), [begin installation](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#begin-installation)) · [Installation troubleshooting: unknown error](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#an-unknown-error-has-occurred-error-during-installation)

## 7. First boot and Initial Setup

At first boot you see the GRUB menu, then the disk passphrase prompt, then **Initial Setup**. A "Failed to start Load Kernel Modules" message during boot is cosmetic, and the FAQ says to ignore it.

| Option | What the docs say |
|---|---|
| **Templates** | Choose which templates to install and which is the default. You can change this later. |
| **Create default system qubes** (sys-net, sys-firewall, default DispVM) | Core qubes, needed for internet access |
| ↳ Make sys-firewall and sys-usb disposable | **On by default.** They start fresh each time. |
| ↳ Make sys-net disposable | **Off by default.** More private, since saved Wi-Fi network names aren't broadcast, but Wi-Fi passwords are forgotten on each start. |
| ↳ Preload disposables | **On by default if there's enough memory.** Keeps disposables ready in the background for faster start. |
| **Create default app qubes** (personal, work, untrusted, vault) | Only suggestions. Delete them or make your own later. |
| **Use a qube to hold all USB controllers** (sys-usb) | A separate qube holds USB controllers, plus devices such as Bluetooth adapters and built-in cameras. |
| ↳ Use sys-net for both networking and USB | Choose this if you connect to the network through a USB modem or USB Wi-Fi adapter. |
| ↳ Automatically accept USB mice | **Discouraged; off by default.** Without it, you confirm each new mouse in dom0, so a malicious device posing as a mouse does nothing until you accept it. |
| ↳ Automatically accept USB keyboard | **Discouraged if you have a non-USB keyboard.** Mostly useful for desktops with only USB keyboards. Laptop keyboards are usually PS/2 internally. |
| **Create Whonix qubes** (sys-whonix, anon-whonix) | For using Tor through Whonix |
| ↳ Update over Tor | dom0 and template updates go through Tor. Updating this way can take a very long time. |
| Use custom storage pool (advanced) | Custom LVM pool and volume group names, for example to dual-boot two Qubes releases |
| Do not configure anything (advanced) | For very advanced users: you set everything up by hand. |

After pressing Done and waiting, you get the login screen.

### If your keyboard is USB

**The risk.** When sys-usb is created, it takes the USB controllers, hidden from dom0 from early boot. If your only keyboard is on one of them, you can't type your disk passphrase or log in.

**Check your keyboard type.** Most laptops connect their built-in keyboard as PS/2; check with `lsusb`. If it's PS/2, keep sys-usb and leave USB keyboard auto-accept off.

**Only a USB keyboard and one USB controller.** The installer won't create sys-usb for you. After installing, update dom0, then run:

```bash
sudo qubesctl state.sls qvm.usb-keyboard
```

This creates sys-usb and lets your USB keyboard reach dom0. The cost: dom0 is exposed to USB devices while you type the disk passphrase. Only input devices are initialized at that stage, but the docs advise unplugging other USB devices during boot.

**Several USB controllers, which is common on desktops.** Dedicate one controller to the keyboard and mouse, and keep it in dom0, limited to input devices:

1. Find the controller's ID (its BDF, or PCI address).
2. Add `rd.qubes.dom0_usb=<BDF>` and `usbcore.authorized_default=0` to `GRUB_CMDLINE_LINUX` in `/etc/default/grub`.
3. Run `grub2-mkconfig -o /boot/grub2/grub.cfg` and reboot.
4. Create sys-usb as normal.

You can also do this at the end of installation: switch to tty2, run `chroot /mnt/sysimage`, and make the changes there. Initial Setup then creates sys-usb even with a USB keyboard, as long as it's on the dedicated controller. The docs label this procedure "Qubes 4.1"; see [§12](#12-out-of-date-or-inconsistent-docs).

**Already locked out?**
- Stop sys-usb from starting automatically, or remove the controllers from it.
- Remove `rd.qubes.hide_all_usb` from the kernel command line to give the controllers back to dom0. Do this only with USB devices you trust.
- A PS/2 keyboard also works for the passphrase.

**The security trade-off.** A qube that holds your keyboard effectively controls the whole system and can record everything you type, including your screen-lock password.

- If only the mouse is on a USB qube, lock the screen every time you step away.
- If the keyboard is on one too, a password alone doesn't protect the screen lock. The docs suggest adding a second factor, such as a YubiKey, another hardware token or a one-time password.

Docs: [Installation guide: first boot](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#first-boot), [Initial Setup](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#initial-setup) · [USB qubes: USB keyboards](https://doc.qubes-os.org/en/latest/user/advanced-topics/usb-qubes.html#usb-keyboards) · [Device handling security: USB](https://doc.qubes-os.org/en/latest/user/security-in-qubes/device-handling-security.html#usb-security) · [USB troubleshooting: keyboard after creating sys-usb](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html#can-t-use-keyboard-or-mouse-after-creating-sys-usb) · [FAQ: Load Kernel Modules](https://doc.qubes-os.org/en/latest/introduction/faq.html#i-see-a-failed-to-start-load-kernel-modules-message-on-boot)

## 8. Right after installing

1. **Update everything at once.** The 4.3 release notes "strongly recommend" this, to get all bug fixes.
   - Open the **Qubes Update** tool from its icon in the notification area or from the Applications Menu under Qubes Tools.
   - Update everything marked YES and MAYBE.
   - Restart dom0 after any Xen or kernel update. Also restart it after `microcode_ctl` updates on Intel or `linux-firmware` updates on AMD.
   - After updating a template, shut it down, then restart the qubes based on it. The updater tries to do this for you.
   - Also restart whatever a security bulletin tells you to.
2. **Subscribe to [qubes-announce](https://doc.qubes-os.org/en/latest/introduction/support.html#qubes-announce).** This low-volume list carries Qubes Security Bulletins (QSBs), and some of them need you to act beyond updating. For canaries, Xen security advisory (XSA) summaries, template releases and end-of-life notices, follow the [Qubes News RSS feed](https://www.qubes-os.org/feed.xml).
3. **Set up backups** with the [Qubes backup tool](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-back-up-restore-and-migrate.html).
4. **Update firmware.** In a dom0 terminal:

   ```bash
   sudo qubes-dom0-update fwupd-qubes-dom0
   sudo qubes-fwupdmgr get-devices
   sudo qubes-fwupdmgr refresh
   sudo qubes-fwupdmgr update
   ```

   - If `get-devices` warns `UEFI capsule updates not available or enabled`, enable UEFI firmware updates in the BIOS. The setting is sometimes called "Windows UEFI Firmware Update".
   - Keep the computer on mains power while it updates.
   - If your computer doesn't support fwupd, follow the maker's instructions, and verify that the update is authentic.
   - On AMD client systems, firmware updates are the *only* way to get microcode fixes.
5. **Optionally, submit an HCL report.**
   - In dom0, run `qubes-hcl-report <qube>`, then paste the contents of the `.yml` file into an email to the qubes-users mailing list.
   - The `-s` option adds support files, which can include serial numbers. Don't post those publicly if that matters to you.
6. **Stay on supported releases.** Qubes releases and template releases reach end of life; upgrade before they do. dom0's Fedora release is the exception and doesn't have to be upgraded. Check the supported-releases page from time to time.
7. **Getting help.** Start with the documentation and the troubleshooting pages, then the forum and mailing lists. The docs ask you not to email individual Qubes team members.

Docs: [Installation guide: next steps](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#next-steps), [getting help](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#getting-help) · [How to update](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html) ([restarting](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html#restarting-after-updating), [microcode](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html#microcode-updates), [firmware](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html#firmware-updates)) · [How to use the HCL](https://doc.qubes-os.org/en/latest/user/hardware/how-to-use-the-hcl.html#generating-and-submitting-new-reports) · [R4.3 release notes: known issues](https://doc.qubes-os.org/en/latest/developer/releases/4_3/release-notes.html#known-issues)

## 9. Boot security in depth

### What disk encryption doesn't cover

LUKS/dm-crypt encrypts everything except `/boot`.

**My note:** `/boot` holds what has to run before the disk is unlocked: GRUB, Xen, the dom0 kernel and the initramfs. Someone with brief physical access could tamper with them to capture your passphrase the next time you type it; this is called an "evil maid" attack. Disk encryption alone can't detect that.

### Secure Boot isn't supported

- Xen's UEFI support is "very basic".
- The Qubes team doesn't sign the binaries involved: `shim.efi`, `xen.efi`, the kernel and the initramfs.
- Secure Boot hasn't been tested with Qubes.
- The FAQ also argues that relying on UEFI integrity isn't the best design.
- It points to **Heads** instead: a non-UEFI secure-boot scheme with very good Qubes support.

### Anti Evil Maid (AEM)

AEM targets exactly the attack above. **My note, from the linked background article:** it uses the TPM to reveal a secret at boot only if the measured boot code is unchanged, so you can tell when someone has tampered with it.

- **Requirements:** a TPM 1.2 interface and a working Intel TXT engine. If you removed parts of the Intel Management Engine with me_cleaner, for example when installing coreboot, AEM won't work. **My note:** TXT is an Intel technology, so the current package is Intel-only.
- **Install:** `sudo qubes-dom0-update anti-evil-maid`, then follow the [qubes-antievilmaid README](https://github.com/QubesOS/qubes-antievilmaid).
- **The trade-off:** by default, AEM needs a USB drive attached directly to dom0, which the security guidelines otherwise forbid. Installing AEM to an internal disk instead has significant security implications of its own.
- **The docs' example:**
  - A frequent traveller with sensitive data may judge an evil-maid attack the bigger risk, and use AEM.
  - A home user may judge a malicious USB drive the bigger risk, and never attach USB storage to dom0.
- **Known issues:** USB 3.0 isn't supported, and AEM doesn't work with an SSD cache.
- **Resealing:** after certain updates you must "reseal" AEM. Security bulletins often say when.

### Open firmware

Certified hardware must run open-source boot firmware such as coreboot. For other computers, the installation-security page mentions users who turn to coreboot, Heads or Skulls. These address the firmware layer, which an operating system can't fix after the fact.

Docs: [FAQ: Is Secure Boot supported?](https://doc.qubes-os.org/en/latest/introduction/faq.html#is-secure-boot-supported) · [Anti Evil Maid](https://doc.qubes-os.org/en/latest/user/security-in-qubes/anti-evil-maid.html) · [How to update: AEM resealing](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html#aem-resealing-after-updating) · [Installation security: trusting your hardware](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/install-security.html#trusting-your-hardware) · [Installation guide: installation destination](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html#installation-destination)

## 10. Troubleshooting quick reference

**Rescue mode,** used by several fixes below: boot the installer, choose "Rescue a Qubes OS system", then press `3` for a shell.

| Symptom | What the docs suggest | Page |
|---|---|---|
| No boot screen; the installed OS loads instead | Fix the boot order. With Windows 10, you may need its advanced reboot. | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#boot-screen-does-not-appear-system-does-not-detect-your-installation-medium) |
| Installer drive misbehaves | Try another drive, verify the ISO, rewrite with another tool | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#trouble-installing-from-usb-stick) |
| `dracut-initqueue timeout` | Rewrite the drive: `sudo dd if=Qubes-RX-x86_64.iso of=/dev/sdY status=progress bs=1048576 && sync` | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#warning-dracut-initqueue-timeout-starting-timeout-scripts-during-installation) |
| Black screen booting from USB | Some laptops can't boot from USB devices over 8 GB. The docs add that a machine with this limit may be too old to run Qubes (see also [§12](#12-out-of-date-or-inconsistent-docs)). | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#installation-from-usb-stick-hangs-on-black-screen) |
| "Not asking for VNC…", "X startup failed", "Pane is dead" | Try UEFI and legacy boot modes. With Nvidia, add `nouveau.modeset=0 rd.driver.blacklist=nouveau video=vesa:off` to the kernel line in the boot menu. | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#not-asking-for-vnc-because-we-don-t-have-a-network-x-startup-failed-aborting-installation-pane-is-dead-error-during-installation) |
| Freezes before the installer appears | With Nvidia, see the forum's Nvidia guide | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#installation-freezes-before-displaying-installer) |
| Freezes at "Setting up Networking" | Network card driver problem. Install drivers offline, or disable the card in the BIOS while installing. Broadcom cards are notorious. | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#installation-freezes-at-setting-up-networking) |
| "Unsupported Hardware Detected" | Enable VT-d/AMD-Vi ([§5](#5-firmware-settings-and-booting-the-installer)) | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#unsupported-hardware-detected-error) |
| "An unknown error has occurred" | Wipe the target drive or delete its partitions, then restart the installer | [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html#an-unknown-error-has-occurred-error-during-installation) |
| Crash or restart on the first boot after installing (some Dell systems) | Needs `efi=attr=uc`. The documented edit may be outdated; see [§12](#12-out-of-date-or-inconsistent-docs). | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#installation-completes-successfully-but-then-system-crash-restarts-on-next-boot) |
| Firmware doesn't see the installed disk | From rescue mode, mount the EFI partition at `/mnt/sysimage/boot/efi` and copy `EFI/qubes/grubx64.efi` to `EFI/BOOT/bootx64.efi` | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#boot-device-not-recognized-after-installing) |
| "Qubes" boot entry gone after a disk change or BIOS update | From rescue mode: `efibootmgr -v -c -u -L Qubes -l /EFI/qubes/grubx64.efi -d /dev/sda -p 1` (adjust the disk and partition number) | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#qubes-boot-option-is-missing-after-removing-attaching-a-disk-or-updating-the-bios) |
| GRUB option changes have no effect | `/boot/efi/EFI/qubes/grub.cfg` should be a small stub that loads `/boot/grub2/grub.cfg`. Reinstall it with `sudo qubes-dom0-update --action=reinstall grub2-common`, then run `grub2-mkconfig` again. | [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html#updating-grub-options-doesn-t-work) |
| Black screen after entering the disk passphrase | Add `efi=no-rs` in `xen.cfg`. Looks outdated; see [§12](#12-out-of-date-or-inconsistent-docs). | [GUI](https://doc.qubes-os.org/en/latest/user/troubleshooting/gui-troubleshooting.html#post-installation-screen-goes-black-and-freezes-following-luks-decryption) |
| Newer hardware misbehaves, for example no audio | `sudo qubes-dom0-update kernel-latest`, reboot, then check with `uname -r` | [hardware](https://doc.qubes-os.org/en/latest/user/troubleshooting/hardware-troubleshooting.html#audio-doesn-t-work-troubleshooting-newer-hardware) |
| Wrong keyboard layout in dom0 | `localectl set-x11-keymap …` in dom0 | [hardware](https://doc.qubes-os.org/en/latest/user/troubleshooting/hardware-troubleshooting.html#keyboard-layout-settings-not-behaving-correctly) |
| Can't type the disk passphrase after creating sys-usb | See "If your keyboard is USB" in [§7](#7-first-boot-and-initial-setup) | [USB](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html#can-t-use-keyboard-or-mouse-after-creating-sys-usb) |
| sys-usb won't start | A USB controller (often USB 3.0) can't be reset. Remove it from sys-usb, or disable USB 3.0 in the BIOS. The `no-strict-reset` option works but is a security risk. | [USB](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html#usb-vm-does-not-boot-after-creating-and-assigning-usb-controllers-to-it) |
| disp-sys-usb won't start | A PCI passthrough problem; see PCI troubleshooting | [USB](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html#disp-sys-usb-does-not-start) |

## 11. Dual booting

The FAQ says you shouldn't install Qubes alongside another operating system, because it's a security risk. If you understand and accept the risk, a [community multibooting guide](https://forum.qubes-os.org/t/18988) starts by explaining the risks.

**My note on why:**
- The other operating system runs with full control of the same hardware.
- It can reach Qubes' unencrypted `/boot` and the firmware, which undercuts the protections above.
- A separate computer is the cleanest way to try Qubes.
- An external drive keeps your main disk untouched, but the same concern applies if that computer also runs another operating system.

Docs: [FAQ: dual-boot/multi-boot](https://doc.qubes-os.org/en/latest/introduction/faq.html#can-i-install-qubes-os-together-with-other-operating-system-dual-boot-multi-boot)

## 12. Out-of-date or inconsistent docs

I found these while reading. Treat the affected instructions with care, or check the forum before relying on them.

1. **Stale boot-menu label.** The installation guide lists "Install Qubes OS **4.2.1** using kernel-latest" as a boot-menu entry.
2. **Typo in file names.** One paragraph on the verifying-signatures page writes `Qubes-RX-86_64.iso`, missing the `x`. The real names end in `x86_64.iso`.
3. **The "smaller than 8 GB" USB tip can't work for 4.3.2.** The installation and UEFI troubleshooting pages tell you to use a USB drive smaller than 8 GB, but the 4.3.2 image is 8.46 GB. The installation troubleshooting page also says the image is "over 4GB", which is outdated.
4. **Template versions moved on.** The 4.3 release notes name Fedora 42 as the default template, while the supported-releases page now lists only Fedora 43 and 44. After installing, check that page and upgrade any template that's no longer listed.
5. **Old-style policy file in the USB keyboard steps.** The manual setup edits `/etc/qubes-rpc/policy/qubes.InputKeyboard`. The glossary and the qrexec docs say policies now live in `/etc/qubes/policy.d/`, and the 4.2 upgrade tool converts old-style files to that format. The `qubesctl state.sls qvm.usb-keyboard` route avoids editing by hand.
6. **4.1-era labels.** The "USB keyboard on a separate USB controller" procedure is titled "Qubes 4.1", and `usbcore.authorized_default=0` is marked "Qubes 4.1 only" in the manual setup.
7. **The Dell `efi=attr=uc` fix may be outdated.** Its `sed` expects a `ucode=scan` line in `EFI/qubes/grub.cfg`. The same page says that file should now be a stub that loads `/boot/grub2/grub.cfg`, so the `sed` may change nothing.
8. **The black-screen fix looks like it's from Qubes 4.0.** It edits `EFI/qubes/xen.cfg`, and its example shows a 2018 kernel (`4.14.18-1.pvops.qubes`). Current UEFI installations boot through GRUB, and 4.3 ships Fedora's GRUB2.
9. **"Unsupported Hardware" workaround.** It's written for Qubes 4.0 and 4.1, and its step 3 says `grub-mkconfig` where dom0 uses `grub2-mkconfig`.
10. **Typo in an Nvidia example.** One Nvidia boot-option example ends with `--- intitrd.img` instead of `initrd.img`.
11. **4.0 references.** Some installation troubleshooting entries still refer to Qubes 4.0.

## 13. Pre-install checklist

- [ ] The CPU has VT-x + EPT or AMD-V + RVI, and VT-d or AMD-Vi; the chipset supports VT-d
- [ ] At least 6 GB RAM and 32 GB free (16 GB and a fast 128 GB SSD recommended)
- [ ] You know whether your keyboard is USB or PS/2 (`lsusb`) and how many USB controllers you have
- [ ] Everything on the target disk and the USB drive is backed up
- [ ] A USB drive of 16 GB or more, ideally with a write-protect switch
- [ ] The master key fingerprint is confirmed from several independent sources
- [ ] `Good signature from "Qubes OS Release 4.3 Signing Key"` on the ISO
- [ ] The ISO is written to the whole device with `dd`, or with Rufus in DD mode
- [ ] Firmware: VT-x/AMD-V on, VT-d/AMD-Vi on, Secure Boot off, USB drive first in the boot order
- [ ] A strong disk passphrase you won't forget (it can't be recovered) and a strong user password
- [ ] Unneeded USB devices unplugged before the first reboot
- [ ] Decisions made for Initial Setup: sys-usb, USB keyboard, disposable sys-net, Whonix
- [ ] Planned for right after installing: update everything, subscribe to qubes-announce, set up backups

## Sources

Docs pages (latest version, doc.qubes-os.org):

- [Installation guide](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/installation-guide.html)
- [Installation security](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/install-security.html)
- [Verifying signatures](https://doc.qubes-os.org/en/latest/project-security/verifying-signatures.html)
- [Qubes security pack](https://doc.qubes-os.org/en/latest/project-security/security-pack.html)
- [System requirements](https://doc.qubes-os.org/en/latest/user/hardware/system-requirements.html)
- [Certified hardware](https://doc.qubes-os.org/en/latest/user/hardware/certified-hardware/certified-hardware.html)
- [How to use the HCL](https://doc.qubes-os.org/en/latest/user/hardware/how-to-use-the-hcl.html)
- [Supported releases](https://doc.qubes-os.org/en/latest/user/downloading-installing-upgrading/supported-releases.html)
- [Qubes R4.3 release notes](https://doc.qubes-os.org/en/latest/developer/releases/4_3/release-notes.html)
- [FAQ](https://doc.qubes-os.org/en/latest/introduction/faq.html)
- [How to update](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-update.html)
- [USB qubes](https://doc.qubes-os.org/en/latest/user/advanced-topics/usb-qubes.html)
- [Device handling security](https://doc.qubes-os.org/en/latest/user/security-in-qubes/device-handling-security.html)
- [Anti evil maid](https://doc.qubes-os.org/en/latest/user/security-in-qubes/anti-evil-maid.html)
- Troubleshooting: [installation](https://doc.qubes-os.org/en/latest/user/troubleshooting/installation-troubleshooting.html), [UEFI](https://doc.qubes-os.org/en/latest/user/troubleshooting/uefi-troubleshooting.html), [GUI](https://doc.qubes-os.org/en/latest/user/troubleshooting/gui-troubleshooting.html), [hardware](https://doc.qubes-os.org/en/latest/user/troubleshooting/hardware-troubleshooting.html), [USB](https://doc.qubes-os.org/en/latest/user/troubleshooting/usb-troubleshooting.html)

Other sources:

- [Downloads page](https://www.qubes-os.org/downloads/) and its data file, [`_data/downloads.yml`](https://github.com/QubesOS/qubesos.github.io/blob/master/_data/downloads.yml)
- [qubes-secpack](https://github.com/QubesOS/qubes-secpack): the keys in `keys/` and the signed digest files in `digests/`
- Community: [recommended hardware](https://forum.qubes-os.org/t/5560), [HCL](https://www.qubes-os.org/hcl/), [multibooting guide](https://forum.qubes-os.org/t/18988)
