# Hermes 公开适配包来源与边界

- 权威源：`host-adapters` 分支 `ec02358bb` 的 `hermes/bootstrap/manifest.json`。
- 源清单 SHA-256：`cb0c19217fc16efd2804c0d5d389bb4919ca6b1be5cd26ef82e04e8d7ff2e613`；源与公开包均列 49 件，其中 22 件字节同源、27 件为公开派生（包括 LF 检出规范化）。
- 公共实现：`qdr_mcp_host_proxy.py` 的唯一权威实现位于源分支 `common/`；本包 `common/` 是源清单列出的生成副本。
- MCP 模板改指安装后的 `qdr_mcp_proxy.py`；专家人格移除内部标识、宿主历史断言与不可随包提供的内部路径。源方法链保留为角色说明，执行体仍需另行安装、授权与本机验真。
- 安装器校验并落位清单文件。`HERMES_HOME` 或 `--dest` 必须给出目标配置根；MCP 模板需渲染、合并与宿主授信。文件落位、安装器自检和代理导入不证明 Hermes 真会话或业务系统通电。

| 路径 | 源 SHA-256 | 公开 SHA-256 |
|:--|:--|:--|
| `mcp.qdr.json` | `44e6b8b78d36d322c34912ffa8aad6158dc983614cc967cc9a3a880b5cbe2e17` | `bb6720f5321c59d102c45ed5fd22815bd307a47f150ff970e1243e20a39ec80a` |
| `qdr_ledger_adapter.py` | `dbe7a1015c8d48898497e3e1501a0eee44570f020a8d59afc8fa4fa1ec28873c` | `85d96ac634b9dcaf625cac6e1bf7e4536922739b7803732168664e3509d0f24e` |
| `qdr_mcp_proxy.py` | `ee794c4bf9d66b4487d4e1fb048edca0b36beee4a08d7f3b8fd8cbaa69b62911` | `ee794c4bf9d66b4487d4e1fb048edca0b36beee4a08d7f3b8fd8cbaa69b62911` |
| `README.md` | `43ae347adc06fd3ce9500ab3cd47e902e623629f37faa87156f196cf2ac92d88` | `5e26e4e5974ed1f8ecb1fdbf94619410035b1788586022aec39f792c449033f3` |
| `distributions/adversarial-auditor/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/adversarial-auditor/distribution.yaml` | `a07b936f5c7c223258b47ae86c2490d0ef1f78c200156777aba4da45b18f4059` | `ed9d0a9b271a8208d178d7145e346fa318b84c28ab00b3cfe86b8c2a56de18a2` |
| `distributions/adversarial-auditor/README.md` | `82e84ead698604e0e7002de144cf48995d19b6e85ccbca54308e8b6209a9525b` | `9f38c02b6d2cb1a3d0bbda022708d1349d22dff8e1428b7bfaedc795d0a3024f` |
| `distributions/adversarial-auditor/SOUL.md` | `a194108803ed5acf15776e8e35bc7219bff423146d33e268e32b8c7a4ce1df48` | `4f3f8fb9f5e07e480562f439e464fa14de322f24a0110f16fbd1d2f837c866d1` |
| `distributions/decision-expert/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/decision-expert/distribution.yaml` | `3e8ae2a883be25d417aa3cc149ebe91056016b5a32a384bdc708ed35e261858b` | `454e7c2e3dcbe0000dd57a4081a3c23bbb350914f80e0e0302d995b3328b2b5f` |
| `distributions/decision-expert/README.md` | `c37dfa04a14dfed49837dcf5fc76c03370e73c63ed7f289ceb51c323e0d108c8` | `c37dfa04a14dfed49837dcf5fc76c03370e73c63ed7f289ceb51c323e0d108c8` |
| `distributions/decision-expert/SOUL.md` | `d7be4b765b858374d1bbb38db693aaae3adf471c82837fa29875a785d0252b0a` | `727f828ec4de91813a1ef3eaf5d4f67befbd6a772815aa056eb7330ac4ea557c` |
| `distributions/full-chain-auditor/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/full-chain-auditor/distribution.yaml` | `dcd80942acbe4a5dc1c40fa11e3e6cdb5128e7b59f51c65918cac690ab0f7a14` | `a2f15895dbfccc775ae95e398055e39216e8ebc5920cbdd634f33dbd4fcb2a8e` |
| `distributions/full-chain-auditor/README.md` | `c8f72c488d6a79631672e93bd57e2d58c8e48056a1c0afaf5a9fa5f052e69c37` | `c8f72c488d6a79631672e93bd57e2d58c8e48056a1c0afaf5a9fa5f052e69c37` |
| `distributions/full-chain-auditor/SOUL.md` | `1213ac9ce0df07f3d2bbd8a537df71f24cc4177fec2aa3596c7fc4c48a257433` | `26ee96c5cb86434a5c2feaf431e747f2a3a633dbd4632ce96bc7372a18f1c6b8` |
| `distributions/governance-audit-team/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/governance-audit-team/distribution.yaml` | `42ce44a387c4fd86f9fd421989dd298f128152a29873be73cabaed7974ed61f3` | `f85f65e1c889adfcaeaaeded39244e0d5ca426382a678298b756c5bf0b9b9682` |
| `distributions/governance-audit-team/README.md` | `a143f0e748f5837eeafddc95c2bf49a8be8ecff21d94920c033866e0faa67e39` | `a143f0e748f5837eeafddc95c2bf49a8be8ecff21d94920c033866e0faa67e39` |
| `distributions/governance-audit-team/SOUL.md` | `aa7fb2b520c1d8944a38c0b32b27263478409de947e6ee20441f6a311a29baf3` | `d007517ea85168dcd1a85aa8c89fe277117b9d4b20fce80beb2fed09e85226dd` |
| `distributions/governance-auditor/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/governance-auditor/distribution.yaml` | `97658f52c770e8957b8628323e8dbd0c14a8d8465da709a8b358fca4c3175bb6` | `9acdde3981ddbdab7f89c6e5c2ca2d8b8997c517aedef6bd5885b69d76d8196e` |
| `distributions/governance-auditor/README.md` | `f030b37d8449cf5326dbf444c104ea59da6814a192c04a47991059161f3d4e08` | `f030b37d8449cf5326dbf444c104ea59da6814a192c04a47991059161f3d4e08` |
| `distributions/governance-auditor/SOUL.md` | `bb1cc52496d3e2245e13a0caf74fd404d2339d0a0bf475d3ad0ae895d1b8934f` | `d8f9da48efa0e63c1ed4c9e83b4495d006a2e67cab52a1c774d9a971a17ba3a1` |
| `distributions/governance-planner/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/governance-planner/distribution.yaml` | `0e558dbd2d5b0757a0d476d90dc8320be286af0aa3c13a2059ea66b7d7fc3eb2` | `3e94fa4273c46fa116488bfc51a2a133705838b897fe3c53f372c2b2c91cab9b` |
| `distributions/governance-planner/README.md` | `7786f901e52936bbb54a772d8096d882db4d3aaaaa486f2b3d1892d2ca68edfa` | `e108bd0e62c50d9da46ed0b2ff39cbc180f6e945d5db71a53e64299d6dc6bc90` |
| `distributions/governance-planner/SOUL.md` | `1ce5be06435bc704e26e1424f8c6c06dcd8e9b3d00bf66f9f8ff5984d7e6f24f` | `683f32e692d17933678342ce3f696a688bf1a73128c7773f418cf5ae611569c5` |
| `distributions/industry-research-analyst/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/industry-research-analyst/distribution.yaml` | `370b96461754e0d118a5ca3e67aa6fdf029c9c1911ed961f0f280c32230f77ff` | `9006cae8d3746903be3788d872027f7471324994dfbf74afe1a4206b394708bc` |
| `distributions/industry-research-analyst/README.md` | `f5e1d6dcf13a00fb73b866c558917de026dd1a1852258ba6bc882c0e6f915f8a` | `f5e1d6dcf13a00fb73b866c558917de026dd1a1852258ba6bc882c0e6f915f8a` |
| `distributions/industry-research-analyst/SOUL.md` | `aaf62c09980ad2f3de06356b9d752a64ba2f16faf0382c1378cac21b8ef25d1c` | `c82e9ee0a4673ed2c686215181c64851a267301fd5fff787a3a0e05d428e2bbc` |
| `distributions/intelligence-analyst/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/intelligence-analyst/distribution.yaml` | `586db6d93634e2caee621fc0733f8021baf9b6b59bd0907a21332e9c0486c4fa` | `f0cc16dcd60c82883699a9ed4f7d23349848b7772f0ed183ed87676fc2e9bd09` |
| `distributions/intelligence-analyst/README.md` | `7bbd9e924431502c6bd8941c497c3b40a37a3a4a823ed8f366bead27fc1a5cf9` | `7bbd9e924431502c6bd8941c497c3b40a37a3a4a823ed8f366bead27fc1a5cf9` |
| `distributions/intelligence-analyst/SOUL.md` | `255493962593954d5ce70bd84a5918b83f832e751f608ee32d0846f4bd79e62c` | `de3df755238c6c5577d1bad78acf2d7c1bd2d8fb8d3563bd6baed6b0c7485202` |
| `distributions/meta-governance-reviewer/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/meta-governance-reviewer/distribution.yaml` | `f695368ee6614286a5520c76a052627c8a20093dae513f9ce532320022461d57` | `746fb5ad07c84804efb43d16dc349e61154d9cb9e501c405589af1028aed8f97` |
| `distributions/meta-governance-reviewer/README.md` | `d6967d5ce5c59224ea5fdf03f3dec7bcb123e0e8c2d8c4734545e0d0263b5168` | `d6967d5ce5c59224ea5fdf03f3dec7bcb123e0e8c2d8c4734545e0d0263b5168` |
| `distributions/meta-governance-reviewer/SOUL.md` | `20d2921cd1688fcfda77079812b5489f7241f1628e7cad9a859fd888f72cafc1` | `f9efb973408840b11e256635b17313dbe10c3931db828c852cde2582ded766fc` |
| `distributions/realtime-feedback-expert/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/realtime-feedback-expert/distribution.yaml` | `77766cf5315300d37cff42e39cad81da57ec0a8517d055ed10ffa99316a6e7e2` | `a56cf1505ac9d6d559c1c9fcd09a5e57b7cdcb6814bd478f0eb7806ed1ca0bdb` |
| `distributions/realtime-feedback-expert/README.md` | `7ec95c0ac6f531d82e66718ec5bb0fc8fc3506b8b268b25b55564e44e8886af8` | `7ec95c0ac6f531d82e66718ec5bb0fc8fc3506b8b268b25b55564e44e8886af8` |
| `distributions/realtime-feedback-expert/SOUL.md` | `0235e4eb3dbe66220c1d3095ddedee0d05ea693f137b294c3a5c49edb324e98a` | `44b5ea6f545610a7957d0c903ff2d441f6109ca5afc06235b9553eb650ca4e21` |
| `distributions/repair-expert/.gitignore` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` | `c8ce291a82b848247992bb03b89d2a2a49edec7efc8afcd08fd8a96c0ab4a67e` |
| `distributions/repair-expert/distribution.yaml` | `f865c3d0fb7831e765fc19cedf910440d3b3705a6f6acb946526a6c961e457d8` | `dbcba69f826321c225f7ba10b75e52f677e12222dd491f75f5972dc05ba3585c` |
| `distributions/repair-expert/README.md` | `7f7d6d719872c7c316f69b3894f3ea46835777fa29af3a5fb9f3d830bf68c4e7` | `7f7d6d719872c7c316f69b3894f3ea46835777fa29af3a5fb9f3d830bf68c4e7` |
| `distributions/repair-expert/SOUL.md` | `35a1494c77ce5fea53da60d0f9c9943bc269b2c0960b6b5fd20b2fd51b4aa126` | `a99356ec4fbdc6141248490e378cdb794eecee5ee8c32fb29711c73b4c241273` |
| `common/qdr_mcp_host_proxy.py` | `c6bcb989782dc15ee84a8264c5807b44af5e899e689670e9f91f9547dcf9b8e8` | `c6bcb989782dc15ee84a8264c5807b44af5e899e689670e9f91f9547dcf9b8e8` |
