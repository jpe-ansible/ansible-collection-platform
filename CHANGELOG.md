# Changelog

## [0.35.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.34.5...v0.35.0) (2027-01-02)


### Features

* **docker_engine:** declare the Docker package source with deb822_repository ([#195](https://github.com/jpe-ansible/ansible-collection-platform/issues/195)) ([bae921e](https://github.com/jpe-ansible/ansible-collection-platform/commit/bae921e4af537c788c8906aa94e04cf762b8a1b9))

## [0.34.5](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.34.4...v0.34.5) (2027-01-02)


### Performance

* **object_storage:** tag the credential step so it can run on its own ([#193](https://github.com/jpe-ansible/ansible-collection-platform/issues/193)) ([cd63765](https://github.com/jpe-ansible/ansible-collection-platform/commit/cd63765d5bbe3531deb11785fdf988c1e16747ea))

## [0.34.4](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.34.3...v0.34.4) (2027-01-02)


### Bug Fixes

* **docker_engine:** keep the image store of a daemon that holds data ([#191](https://github.com/jpe-ansible/ansible-collection-platform/issues/191)) ([2600086](https://github.com/jpe-ansible/ansible-collection-platform/commit/2600086996dcce282f8ce26388e451b5bbd2c355))

## [0.34.3](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.34.2...v0.34.3) (2027-01-02)


### Bug Fixes

* **guest_upgrade:** skip failed timers whose file is gone ([#189](https://github.com/jpe-ansible/ansible-collection-platform/issues/189)) ([757e9ac](https://github.com/jpe-ansible/ansible-collection-platform/commit/757e9acc49b571a8281d7e3969dfc073c18f2352))

## [0.34.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.34.1...v0.34.2) (2027-01-02)


### Bug Fixes

* **ntp:** report no change for the staging file ([#186](https://github.com/jpe-ansible/ansible-collection-platform/issues/186)) ([c09ca28](https://github.com/jpe-ansible/ansible-collection-platform/commit/c09ca28b7e89292c999ea1ff8c90225f2081397a))
* **postgres:** report no change for the staged exporter package ([#187](https://github.com/jpe-ansible/ansible-collection-platform/issues/187)) ([c194224](https://github.com/jpe-ansible/ansible-collection-platform/commit/c194224f1c2120531d79a8112af646709ad3831f))

## [0.34.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.34.0...v0.34.1) (2027-01-02)


### Bug Fixes

* read the package index once per hour in install steps ([#183](https://github.com/jpe-ansible/ansible-collection-platform/issues/183)) ([e2b796b](https://github.com/jpe-ansible/ansible-collection-platform/commit/e2b796bd6a77954d71d52e4958b8e9504a63e38d))

## [0.34.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.33.0...v0.34.0) (2027-01-02)


### Features

* **proxmox_backup_server:** create a read-only metrics identity ([#181](https://github.com/jpe-ansible/ansible-collection-platform/issues/181)) ([d9cb9c2](https://github.com/jpe-ansible/ansible-collection-platform/commit/d9cb9c2892f393ab24d6280ce2d4abe6d7cf43a8))

## [0.33.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.32.3...v0.33.0) (2027-01-02)


### Features

* **ssh_ca_trust:** manage a container as an ordinary host ([#177](https://github.com/jpe-ansible/ansible-collection-platform/issues/177)) ([354aef9](https://github.com/jpe-ansible/ansible-collection-platform/commit/354aef961671160033ec01be84fef9705848ba25))


### Bug Fixes

* **guest_upgrade:** upgrade with the same apt action that a check run lists ([#179](https://github.com/jpe-ansible/ansible-collection-platform/issues/179)) ([f20fbfd](https://github.com/jpe-ansible/ansible-collection-platform/commit/f20fbfdb1dc807d4b3cd8bd6ae89425b2f5390df))

## [0.32.3](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.32.2...v0.32.3) (2027-01-01)


### Performance

* **technitium_dns:** read the guest map and the forwarder zones once ([#176](https://github.com/jpe-ansible/ansible-collection-platform/issues/176)) ([641607e](https://github.com/jpe-ansible/ansible-collection-platform/commit/641607e6b5f84dc858fdf84714320e4a47b6f4a6))

## [0.32.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.32.1...v0.32.2) (2027-01-01)


### Bug Fixes

* **sqlite_backup:** let a trial run pass on a new host ([#174](https://github.com/jpe-ansible/ansible-collection-platform/issues/174)) ([ac543c6](https://github.com/jpe-ansible/ansible-collection-platform/commit/ac543c6df96cbd9bb8110924c8d7f8fdb2afaffc))

## [0.32.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.32.0...v0.32.1) (2027-01-01)


### Performance

* **ssh_ca_trust:** push the trust into a container with one pct exec ([#172](https://github.com/jpe-ansible/ansible-collection-platform/issues/172)) ([dce73b4](https://github.com/jpe-ansible/ansible-collection-platform/commit/dce73b430ab0ac63be9f3d064c3bb36ada3ad0f3))

## [0.32.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.31.2...v0.32.0) (2027-01-01)


### Features

* **object_storage:** push the store's metrics over OTLP ([#170](https://github.com/jpe-ansible/ansible-collection-platform/issues/170)) ([bc47da2](https://github.com/jpe-ansible/ansible-collection-platform/commit/bc47da2647d3005926171bf96ecf56938d08ae1a))

## [0.31.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.31.1...v0.31.2) (2026-12-31)


### Bug Fixes

* **proxmox_backup_server:** check the certificate of the secret store ([#137](https://github.com/jpe-ansible/ansible-collection-platform/issues/137)) ([759170c](https://github.com/jpe-ansible/ansible-collection-platform/commit/759170c1c540274a4fe8ff4cb5fe56ef26aedcd4))

## [0.31.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.31.0...v0.31.1) (2026-12-31)


### Bug Fixes

* **curl_urls:** pass ping addresses through curl's config input ([#135](https://github.com/jpe-ansible/ansible-collection-platform/issues/135)) ([bbc9285](https://github.com/jpe-ansible/ansible-collection-platform/commit/bbc928501bbe9c5833275bd300d54b7e17a2e8ee))

## [0.31.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.30.2...v0.31.0) (2026-12-31)


### Features

* **baseline:** prefer Debian backports for selected packages ([#162](https://github.com/jpe-ansible/ansible-collection-platform/issues/162)) ([6e03063](https://github.com/jpe-ansible/ansible-collection-platform/commit/6e030637d1a2f7aa05916407df93ac4eed719ba0))

## [0.30.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.30.1...v0.30.2) (2026-12-31)


### Bug Fixes

* **postgres:** let a restore drill pass for an app in use ([#165](https://github.com/jpe-ansible/ansible-collection-platform/issues/165)) ([db16064](https://github.com/jpe-ansible/ansible-collection-platform/commit/db16064de1c3eac39bddd81f2e45e8e67b76ebc9))

## [0.30.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.30.0...v0.30.1) (2026-12-31)


### Bug Fixes

* **postgres:** create the drill database like a managed one ([#163](https://github.com/jpe-ansible/ansible-collection-platform/issues/163)) ([8aaa582](https://github.com/jpe-ansible/ansible-collection-platform/commit/8aaa5824ab5ab0077772bde7da6bfb0eb82339a3))

## [0.30.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.29.0...v0.30.0) (2026-12-30)


### Features

* **baseline:** add a monitoring-only form ([#160](https://github.com/jpe-ansible/ansible-collection-platform/issues/160)) ([46e3dfd](https://github.com/jpe-ansible/ansible-collection-platform/commit/46e3dfdd0fa2ca147e0798d122c53909ee7a7776))
* **baseline:** add a monitoring-only form for hosts with their own service rules ([46e3dfd](https://github.com/jpe-ansible/ansible-collection-platform/commit/46e3dfdd0fa2ca147e0798d122c53909ee7a7776))

## [0.29.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.28.3...v0.29.0) (2026-12-30)


### Features

* **sanoid:** accept a declared replica target outside the pool subtree ([#157](https://github.com/jpe-ansible/ansible-collection-platform/issues/157)) ([bb0e494](https://github.com/jpe-ansible/ansible-collection-platform/commit/bb0e4949f1dd821059e09d1048aa55275312b0b6))
* **syncoid:** report replicas that no job declares ([#158](https://github.com/jpe-ansible/ansible-collection-platform/issues/158)) ([26ded1f](https://github.com/jpe-ansible/ansible-collection-platform/commit/26ded1fbb76993c8a869f090d5c2281357ae2043))

## [0.28.3](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.28.2...v0.28.3) (2026-12-30)


### Bug Fixes

* **deps:** take ansible.utils from its git source ([#154](https://github.com/jpe-ansible/ansible-collection-platform/issues/154)) ([61b4c21](https://github.com/jpe-ansible/ansible-collection-platform/commit/61b4c213b191813b26898dcd42556eb63225f554))
* **syncoid:** read the replicated guests before the job list is rendered ([#155](https://github.com/jpe-ansible/ansible-collection-platform/issues/155)) ([d7ef3d4](https://github.com/jpe-ansible/ansible-collection-platform/commit/d7ef3d4bd60c973b6bb8d3d5de8062b573da4f40))

## [0.28.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.28.1...v0.28.2) (2026-12-29)


### Bug Fixes

* **local_identities:** write each backup ingress key on its own line ([#151](https://github.com/jpe-ansible/ansible-collection-platform/issues/151)) ([3fa7426](https://github.com/jpe-ansible/ansible-collection-platform/commit/3fa7426ad99e3e37e1edbd0ad4f9a412e8c27585))
* **syncoid:** report the declared jobs at the start of each run's log ([#152](https://github.com/jpe-ansible/ansible-collection-platform/issues/152)) ([5707e1d](https://github.com/jpe-ansible/ansible-collection-platform/commit/5707e1dcb61bfcda635fc6861e126d930cb67b14))

## [0.28.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.28.0...v0.28.1) (2026-12-29)


### Bug Fixes

* **nixos_deploy:** use the ssh login of the job for the rebuild ([#149](https://github.com/jpe-ansible/ansible-collection-platform/issues/149)) ([66bd34b](https://github.com/jpe-ansible/ansible-collection-platform/commit/66bd34b9fe2a0444c94cb25398b1efdfef3a7c4c))

## [0.28.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.27.1...v0.28.0) (2026-12-29)


### Features

* **ssh_ca_trust:** let a caller require trust on every running VM ([#147](https://github.com/jpe-ansible/ansible-collection-platform/issues/147)) ([49bd7b1](https://github.com/jpe-ansible/ansible-collection-platform/commit/49bd7b1b68a8692265ad2b84bf31cc238fed6ff3))

## [0.27.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.27.0...v0.27.1) (2026-12-29)


### Bug Fixes

* **object_storage:** read the policy list once per run ([#145](https://github.com/jpe-ansible/ansible-collection-platform/issues/145)) ([71899ff](https://github.com/jpe-ansible/ansible-collection-platform/commit/71899ff47803a63bb9c3e6ea6b4fad4165889d4f))

## [0.27.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.26.2...v0.27.0) (2026-12-29)


### Features

* **postgres:** reset one managed database on request ([#143](https://github.com/jpe-ansible/ansible-collection-platform/issues/143)) ([7274b87](https://github.com/jpe-ansible/ansible-collection-platform/commit/7274b871d6f11b2fa73f6b8cd713085b8faaf46c))

## [0.26.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.26.1...v0.26.2) (2026-12-29)


### Bug Fixes

* **proxmox_backup_server:** verify the release key of each suite ([#141](https://github.com/jpe-ansible/ansible-collection-platform/issues/141)) ([a99147a](https://github.com/jpe-ansible/ansible-collection-platform/commit/a99147a58f556d03ecbf246b3aaffa9f5dfe72a7))

## [0.26.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.26.0...v0.26.1) (2026-12-29)


### Bug Fixes

* **data_disk:** mount only over an empty directory or the declared disk ([#138](https://github.com/jpe-ansible/ansible-collection-platform/issues/138)) ([8cd82a4](https://github.com/jpe-ansible/ansible-collection-platform/commit/8cd82a49d2fddc27e40610bd235b6470467aae2b))
* **object_storage:** compare whole policies and name missing inputs ([#139](https://github.com/jpe-ansible/ansible-collection-platform/issues/139)) ([629f002](https://github.com/jpe-ansible/ansible-collection-platform/commit/629f0022d9ee49fb82af5496bebad824d756dabf))

## [0.26.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.25.8...v0.26.0) (2026-12-29)


### Features

* **guest_upgrade:** upgrade a Debian guest and check that it still serves ([#133](https://github.com/jpe-ansible/ansible-collection-platform/issues/133)) ([19fb0ab](https://github.com/jpe-ansible/ansible-collection-platform/commit/19fb0abbcf117a738c0b9ce7bdaa1249481a985f))

## [0.25.8](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.25.7...v0.25.8) (2026-12-29)


### Bug Fixes

* **postgres:** keep a dump only after it was read in full ([#131](https://github.com/jpe-ansible/ansible-collection-platform/issues/131)) ([a54713c](https://github.com/jpe-ansible/ansible-collection-platform/commit/a54713cabb05a7f6aff29fb249dd4365db7249d8))
* **postgres:** write the replication password on a running standby ([#132](https://github.com/jpe-ansible/ansible-collection-platform/issues/132)) ([912cd9b](https://github.com/jpe-ansible/ansible-collection-platform/commit/912cd9bf4540be27856dd6f6d83dbeeff0200632))
* **sqlite_backup:** keep a copy only after its integrity check ([#130](https://github.com/jpe-ansible/ansible-collection-platform/issues/130)) ([9e0bc71](https://github.com/jpe-ansible/ansible-collection-platform/commit/9e0bc716b7cecdc2ae8320999a135a9234f2825b))

## [0.25.7](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.25.6...v0.25.7) (2026-12-29)


### Bug Fixes

* **postgres:** load a stored preload library with the next allowed restart ([#128](https://github.com/jpe-ansible/ansible-collection-platform/issues/128)) ([bd870b8](https://github.com/jpe-ansible/ansible-collection-platform/commit/bd870b8fdee536da61d47ba2bd4636e2377009ba))

## [0.25.6](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.25.5...v0.25.6) (2026-12-29)


### Bug Fixes

* **haproxy:** keep the proxy configuration readable by root only ([#126](https://github.com/jpe-ansible/ansible-collection-platform/issues/126)) ([9b4e13c](https://github.com/jpe-ansible/ansible-collection-platform/commit/9b4e13cb90a727e9b5f710752189a972e13f1f61))
* **nixos_deploy:** end the rebuild before the job limit ([#123](https://github.com/jpe-ansible/ansible-collection-platform/issues/123)) ([42fd822](https://github.com/jpe-ansible/ansible-collection-platform/commit/42fd82242a210cf9ef3cba1a2f2d4a7f4fe0cb8b))
* **postgres:** pass the backup health-check URL in an environment file ([#127](https://github.com/jpe-ansible/ansible-collection-platform/issues/127)) ([6d89075](https://github.com/jpe-ansible/ansible-collection-platform/commit/6d8907583737bf5cdbf9c26b68e99b55fdd1d377))
* **pve_host_systemd_units:** restart a started service when its unit changes ([#125](https://github.com/jpe-ansible/ansible-collection-platform/issues/125)) ([8682ad6](https://github.com/jpe-ansible/ansible-collection-platform/commit/8682ad6839da0116943c36d8e0ab7e469be13446))

## [0.25.5](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.25.4...v0.25.5) (2026-12-29)


### Bug Fixes

* read the installed state in check runs ([#117](https://github.com/jpe-ansible/ansible-collection-platform/issues/117)) ([3af3450](https://github.com/jpe-ansible/ansible-collection-platform/commit/3af345034ec5a9fb41310e564e7f70175643e4f6))
* require complete backup and time server inputs ([#118](https://github.com/jpe-ansible/ansible-collection-platform/issues/118)) ([336ca1a](https://github.com/jpe-ansible/ansible-collection-platform/commit/336ca1aa6f059216bfe752965fceae175150488b))
* **traefik:** verify the release archive against its published checksum ([#119](https://github.com/jpe-ansible/ansible-collection-platform/issues/119)) ([75a414d](https://github.com/jpe-ansible/ansible-collection-platform/commit/75a414d94807ddb188c90720ecbbe85e5814ce92))

## [0.25.4](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.25.3...v0.25.4) (2026-12-29)


### Bug Fixes

* **galaxy:** ship only the files of the collection ([#115](https://github.com/jpe-ansible/ansible-collection-platform/issues/115)) ([e6de3df](https://github.com/jpe-ansible/ansible-collection-platform/commit/e6de3df11fb66eae9f1a8c4bd83b0b35f1fb1266))

## [0.25.3](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.25.2...v0.25.3) (2026-12-29)


### Bug Fixes

* **postgres:** require an elected leader after the bootstrap ([#114](https://github.com/jpe-ansible/ansible-collection-platform/issues/114)) ([1dc2e90](https://github.com/jpe-ansible/ansible-collection-platform/commit/1dc2e9095f35677d973b33dc8cb6bb7016c094b3))
* **technitium_dns:** continue only on an accepted API answer ([#112](https://github.com/jpe-ansible/ansible-collection-platform/issues/112)) ([4152b01](https://github.com/jpe-ansible/ansible-collection-platform/commit/4152b01f7888680114e19c61ac0d97430f7ae37e))

## [0.25.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.25.1...v0.25.2) (2026-12-28)


### Bug Fixes

* **object_storage:** let 256 object reads run at once ([#109](https://github.com/jpe-ansible/ansible-collection-platform/issues/109)) ([7813ac1](https://github.com/jpe-ansible/ansible-collection-platform/commit/7813ac1bedb84a47d436c2e7bbdabd2e115e8d57))

## [0.25.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.25.0...v0.25.1) (2026-12-28)


### Bug Fixes

* **renovate:** track every version pin ([#107](https://github.com/jpe-ansible/ansible-collection-platform/issues/107)) ([2943be1](https://github.com/jpe-ansible/ansible-collection-platform/commit/2943be105abf558ae74fbdd67a75593a4ca0b3a9))

## [0.25.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.24.1...v0.25.0) (2026-12-27)


### Features

* **object_storage:** issue keys for the inventory bucket ([#105](https://github.com/jpe-ansible/ansible-collection-platform/issues/105)) ([f732fb0](https://github.com/jpe-ansible/ansible-collection-platform/commit/f732fb0220584bcd7bb30b4ad1897ac9ad4d2c28))

## [0.24.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.24.0...v0.24.1) (2026-12-27)


### Bug Fixes

* **postgres:** run the pgBackRest clean-up as a unit of its own ([#103](https://github.com/jpe-ansible/ansible-collection-platform/issues/103)) ([7978df6](https://github.com/jpe-ansible/ansible-collection-platform/commit/7978df6ad0d28801006dcb511571407f211219b0))
* **proxmox_backup_server:** report the last finished task while one runs ([#102](https://github.com/jpe-ansible/ansible-collection-platform/issues/102)) ([fd45c81](https://github.com/jpe-ansible/ansible-collection-platform/commit/fd45c811f0b40d30040e4dc3c129addf6cfe582b))

## [0.24.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.23.1...v0.24.0) (2026-12-27)


### Features

* **sqlite_backup:** add the role ([#100](https://github.com/jpe-ansible/ansible-collection-platform/issues/100)) ([bbbca46](https://github.com/jpe-ansible/ansible-collection-platform/commit/bbbca4616acfa00f56545dadb4c31d0a06d2d251))

## [0.23.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.23.0...v0.23.1) (2026-12-27)


### Bug Fixes

* **nas_storage:** render a share that does not set browsable ([#98](https://github.com/jpe-ansible/ansible-collection-platform/issues/98)) ([1f57599](https://github.com/jpe-ansible/ansible-collection-platform/commit/1f57599f44a1ad2c774540dd40586ad607693076))

## [0.23.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.22.0...v0.23.0) (2026-12-27)


### Features

* add standby, share, trust and power roles ([#93](https://github.com/jpe-ansible/ansible-collection-platform/issues/93)) ([78caba7](https://github.com/jpe-ansible/ansible-collection-platform/commit/78caba74be1cb29ab1879138e92d7a26a29ba8a3))


### Bug Fixes

* **deps:** update ansible.windows to 3.10.0 ([#95](https://github.com/jpe-ansible/ansible-collection-platform/issues/95)) ([4f5bc3e](https://github.com/jpe-ansible/ansible-collection-platform/commit/4f5bc3eaccd1b1aac6162508238f117e41f6855e))

## [0.22.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.21.0...v0.22.0) (2026-12-27)


### Features

* add operating-system baseline roles ([#91](https://github.com/jpe-ansible/ansible-collection-platform/issues/91)) ([029023e](https://github.com/jpe-ansible/ansible-collection-platform/commit/029023e298e2167a9b5ba268f3eef802c36e58c1))

## [0.21.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.20.0...v0.21.0) (2026-12-27)


### Features

* add the nixos_deploy role ([#88](https://github.com/jpe-ansible/ansible-collection-platform/issues/88)) ([b8bdb3b](https://github.com/jpe-ansible/ansible-collection-platform/commit/b8bdb3b15d3e669ff651b131e08c1ebc6c0d3728))
* **squid:** support authenticated parent proxies ([#89](https://github.com/jpe-ansible/ansible-collection-platform/issues/89)) ([56eb90a](https://github.com/jpe-ansible/ansible-collection-platform/commit/56eb90a2876a9790bc6902dcb33dce42611234a8))

## [0.20.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.19.0...v0.20.0) (2026-12-26)


### Features

* **traefik:** add restricted single-path listeners ([#86](https://github.com/jpe-ansible/ansible-collection-platform/issues/86)) ([043b0c3](https://github.com/jpe-ansible/ansible-collection-platform/commit/043b0c33e52771d1803e49901d97d9b99afeb49c))

## [0.19.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.18.1...v0.19.0) (2026-12-25)


### Features

* meet the Ansible collection requirements ([#83](https://github.com/jpe-ansible/ansible-collection-platform/issues/83)) ([403e3b8](https://github.com/jpe-ansible/ansible-collection-platform/commit/403e3b8117793f5c70b9f0bf09a85ffb0fc4fd78))

## [0.18.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.18.0...v0.18.1) (2026-12-25)


### Bug Fixes

* **object_storage:** pin RustFS to 1.0.6 and skip 1.0.7 ([#80](https://github.com/jpe-ansible/ansible-collection-platform/issues/80)) ([2da2614](https://github.com/jpe-ansible/ansible-collection-platform/commit/2da2614577668e67bdd815cca9e6188a328aa2e6))

## [0.18.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.17.1...v0.18.0) (2026-12-25)


### Features

* **squid:** send a profile's clients out through a parent proxy only ([#70](https://github.com/jpe-ansible/ansible-collection-platform/issues/70)) ([063c32d](https://github.com/jpe-ansible/ansible-collection-platform/commit/063c32db23e22a5fc41463c33a7078934352aa1b))

## [0.17.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.17.0...v0.17.1) (2026-12-25)


### Bug Fixes

* **technitium_dns:** pass credentials to curl through a file descriptor ([#75](https://github.com/jpe-ansible/ansible-collection-platform/issues/75)) ([11b5b71](https://github.com/jpe-ansible/ansible-collection-platform/commit/11b5b71873aeb6512b4a6a3fb056461ebc2a42fd))

## [0.17.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.16.0...v0.17.0) (2026-12-25)


### Features

* describe the arguments of object_storage, postgres and technitium_dns ([#71](https://github.com/jpe-ansible/ansible-collection-platform/issues/71)) ([d0c50e8](https://github.com/jpe-ansible/ansible-collection-platform/commit/d0c50e88e482d2f7c6119fdd56b3018a75600cc8))

## [0.16.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.15.0...v0.16.0) (2026-12-24)


### Features

* **agent:** qwen-code-local run j-50980503cfa55895 ([a658381](https://github.com/jpe-ansible/ansible-collection-platform/commit/a6583817933ce0ad6caaf39a8fda31ca91f474fe))
* **agent:** qwen-code-local run j-a2a65ef834020878 ([1736ecc](https://github.com/jpe-ansible/ansible-collection-platform/commit/1736ecc95e07d30f694b19f98a6a48644e9fc88a))
* describe the arguments of haproxy ([#66](https://github.com/jpe-ansible/ansible-collection-platform/issues/66)) ([a658381](https://github.com/jpe-ansible/ansible-collection-platform/commit/a6583817933ce0ad6caaf39a8fda31ca91f474fe))
* describe the arguments of traefik ([#65](https://github.com/jpe-ansible/ansible-collection-platform/issues/65)) ([1736ecc](https://github.com/jpe-ansible/ansible-collection-platform/commit/1736ecc95e07d30f694b19f98a6a48644e9fc88a))

## [0.15.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.14.0...v0.15.0) (2026-12-24)


### Features

* describe the arguments of proxmox_backup_server ([#62](https://github.com/jpe-ansible/ansible-collection-platform/issues/62)) ([0b61a2d](https://github.com/jpe-ansible/ansible-collection-platform/commit/0b61a2dc3813835fcad8fd33831a8a93c7b8e25d))

## [0.14.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.13.0...v0.14.0) (2026-12-24)


### Features

* **agent:** qwen-code-local run j-2b7733bc830edcfc ([cc9e3b4](https://github.com/jpe-ansible/ansible-collection-platform/commit/cc9e3b49392cf3d05eaf37bb6847abf3003bf50e))
* **agent:** qwen-code-local run j-39be7ab05ccdd493 ([f0e7695](https://github.com/jpe-ansible/ansible-collection-platform/commit/f0e76956e5939183dc2dc8d698471a6a5b292678))
* describe the arguments of restic_backup ([#61](https://github.com/jpe-ansible/ansible-collection-platform/issues/61)) ([cc9e3b4](https://github.com/jpe-ansible/ansible-collection-platform/commit/cc9e3b49392cf3d05eaf37bb6847abf3003bf50e))
* describe the arguments of vdi_local_routes and windows_baseline and workstation_connections ([#63](https://github.com/jpe-ansible/ansible-collection-platform/issues/63)) ([f0e7695](https://github.com/jpe-ansible/ansible-collection-platform/commit/f0e76956e5939183dc2dc8d698471a6a5b292678))

## [0.13.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.12.0...v0.13.0) (2026-12-24)


### Features

* **agent:** qwen-code-local run j-8e1bee80fec979f4 ([67715a9](https://github.com/jpe-ansible/ansible-collection-platform/commit/67715a99baf02a81b83bae436f54f3ee2841fdbb))
* describe the arguments of squid and systemd_restart_policy ([#59](https://github.com/jpe-ansible/ansible-collection-platform/issues/59)) ([67715a9](https://github.com/jpe-ansible/ansible-collection-platform/commit/67715a99baf02a81b83bae436f54f3ee2841fdbb))

## [0.12.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.11.0...v0.12.0) (2026-12-24)


### Features

* describe the arguments of technitium_install and keepalived and docker_engine ([#57](https://github.com/jpe-ansible/ansible-collection-platform/issues/57)) ([c276145](https://github.com/jpe-ansible/ansible-collection-platform/commit/c2761452ac47c1f651d4055982e79e9d385a21c1))

## [0.11.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.10.0...v0.11.0) (2026-12-24)


### Features

* **agent:** qwen-code-local run j-b3a7f0de42b22c90 ([1e6728b](https://github.com/jpe-ansible/ansible-collection-platform/commit/1e6728bd82ae66bc261859d1f6de757e960536c3))
* describe the arguments of ntp and log_policy and apt_recovery and apt_pinned_package and ssh_ca_trust ([#55](https://github.com/jpe-ansible/ansible-collection-platform/issues/55)) ([1e6728b](https://github.com/jpe-ansible/ansible-collection-platform/commit/1e6728bd82ae66bc261859d1f6de757e960536c3))

## [0.10.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.9.1...v0.10.0) (2026-12-24)


### Features

* **squid:** add the forward proxy role ([#52](https://github.com/jpe-ansible/ansible-collection-platform/issues/52)) ([f2900d9](https://github.com/jpe-ansible/ansible-collection-platform/commit/f2900d93a6b76bd0193d0d04f817d3319d847d4a))

## [0.9.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.9.0...v0.9.1) (2026-12-23)


### Bug Fixes

* **technitium_dns:** write only the records that differ ([#48](https://github.com/jpe-ansible/ansible-collection-platform/issues/48)) ([163ab54](https://github.com/jpe-ansible/ansible-collection-platform/commit/163ab54a105d0a5235de58cecd5afea7d0669967))

## [0.9.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.8.0...v0.9.0) (2026-12-23)


### Features

* **technitium_dns:** read the guests from the published inventory ([#46](https://github.com/jpe-ansible/ansible-collection-platform/issues/46)) ([d443477](https://github.com/jpe-ansible/ansible-collection-platform/commit/d443477ad99a199bf15c62443edcac08c583c66d))

## [0.8.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.7.3...v0.8.0) (2026-12-23)


### Features

* **docker_engine:** support a proxy for image pulls ([#41](https://github.com/jpe-ansible/ansible-collection-platform/issues/41)) ([a5faf91](https://github.com/jpe-ansible/ansible-collection-platform/commit/a5faf91606f02fd07ebd200a43dde0b605b62757))

## [0.7.3](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.7.2...v0.7.3) (2026-12-23)


### Bug Fixes

* **traefik:** keep the previous configuration file on the guest ([#39](https://github.com/jpe-ansible/ansible-collection-platform/issues/39)) ([9fdb3f1](https://github.com/jpe-ansible/ansible-collection-platform/commit/9fdb3f187110e2a7c937342228dd3f978819e508))

## [0.7.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.7.1...v0.7.2) (2026-12-23)


### Bug Fixes

* **roles:** bring the ingress and name service roles level with their source ([#36](https://github.com/jpe-ansible/ansible-collection-platform/issues/36)) ([7d6b63a](https://github.com/jpe-ansible/ansible-collection-platform/commit/7d6b63ac7a23b6ae2d663055171a172131e684fb))

## [0.7.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.7.0...v0.7.1) (2026-12-23)


### Bug Fixes

* **ntp:** let a dry run pass on a guest without chrony ([#34](https://github.com/jpe-ansible/ansible-collection-platform/issues/34)) ([109990f](https://github.com/jpe-ansible/ansible-collection-platform/commit/109990fba85b20b585d231931d9eb47d4b57b205))

## [0.7.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.6.0...v0.7.0) (2026-12-23)


### Features

* **baseline:** configure the package caches first ([#32](https://github.com/jpe-ansible/ansible-collection-platform/issues/32)) ([330a805](https://github.com/jpe-ansible/ansible-collection-platform/commit/330a8054042b738613b2ab927d9f03f23a2d5c29))

## [0.6.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.5.0...v0.6.0) (2026-12-23)


### Features

* **roles:** take over the current state of the database and storage roles ([#28](https://github.com/jpe-ansible/ansible-collection-platform/issues/28)) ([18d7087](https://github.com/jpe-ansible/ansible-collection-platform/commit/18d70873930f5f122e2d58eb56a96019f7c45887))

## [0.5.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.4.0...v0.5.0) (2026-12-23)


### Features

* **baseline:** add one playbook for the guest baseline ([#29](https://github.com/jpe-ansible/ansible-collection-platform/issues/29)) ([400be10](https://github.com/jpe-ansible/ansible-collection-platform/commit/400be10ac5e1f1fb2ca96da0280649aa647300fa))

## [0.4.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.3.2...v0.4.0) (2026-12-23)


### Features

* **log_policy:** install the journald limits only when enabled ([#26](https://github.com/jpe-ansible/ansible-collection-platform/issues/26)) ([867ba9f](https://github.com/jpe-ansible/ansible-collection-platform/commit/867ba9f8aad226f5c78eef0ec7565a3f3b2a10f6))

## [0.3.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.3.1...v0.3.2) (2026-12-23)


### Bug Fixes

* **docker_engine:** read the registry mirror from package_cache_registry ([#24](https://github.com/jpe-ansible/ansible-collection-platform/issues/24)) ([1ecb13f](https://github.com/jpe-ansible/ansible-collection-platform/commit/1ecb13ff7a7ec169a2a0d8c64ef6c7f849e47b20))

## [0.3.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.3.0...v0.3.1) (2026-12-21)


### Bug Fixes

* **roles:** sync shared roles with the source ([#22](https://github.com/jpe-ansible/ansible-collection-platform/issues/22)) ([7462ce5](https://github.com/jpe-ansible/ansible-collection-platform/commit/7462ce5fec54be6d0946b89e0909a448e1b59c60))

## [0.3.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.2.2...v0.3.0) (2026-12-20)


### Features

* **storage:** add shared disk and log baseline ([#19](https://github.com/jpe-ansible/ansible-collection-platform/issues/19)) ([ea9e935](https://github.com/jpe-ansible/ansible-collection-platform/commit/ea9e93538aeca47388d531d371d9c5a29f88adca))

## [0.2.2](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.2.1...v0.2.2) (2026-12-12)


### Bug Fixes

* **ci:** run the merge gate even when the run is cancelled ([#13](https://github.com/jpe-ansible/ansible-collection-platform/issues/13)) ([77045d0](https://github.com/jpe-ansible/ansible-collection-platform/commit/77045d040cea0acbb67582f176ce35ff697be0d1))

## [0.2.1](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.2.0...v0.2.1) (2026-12-12)


### Bug Fixes

* **ci:** fail the merge gate when any CI job fails ([#8](https://github.com/jpe-ansible/ansible-collection-platform/issues/8)) ([54c893e](https://github.com/jpe-ansible/ansible-collection-platform/commit/54c893ec2e369b3c2f238fad52f5e79f11c7f4a9))
* **release:** publish releases instead of leaving them as drafts ([#10](https://github.com/jpe-ansible/ansible-collection-platform/issues/10)) ([78a7bcc](https://github.com/jpe-ansible/ansible-collection-platform/commit/78a7bcca4b7ac056a2745594985605910f52832d))

## [0.2.0](https://github.com/jpe-ansible/ansible-collection-platform/compare/v0.1.0...v0.2.0) (2026-12-12)


### Features

* publish under the jacobpevans Galaxy namespace ([#5](https://github.com/jpe-ansible/ansible-collection-platform/issues/5)) ([3fe5701](https://github.com/jpe-ansible/ansible-collection-platform/commit/3fe570122eb94a3544424814b80cb97e75d67b1c))

## 0.1.0 (2026-12-07)


### Features

* import the platform roles ([#1](https://github.com/jpe-ansible/ansible-collection-platform/issues/1)) ([6220a44](https://github.com/jpe-ansible/ansible-collection-platform/commit/6220a44ae12f463ee8b792488704d22fb6f160ea))


### Bug Fixes

* start releases at 0.1.0 ([#3](https://github.com/jpe-ansible/ansible-collection-platform/issues/3)) ([cfb1ccb](https://github.com/jpe-ansible/ansible-collection-platform/commit/cfb1ccb151a841db5959e37383ebe63c45aad2fd))

## Changelog
