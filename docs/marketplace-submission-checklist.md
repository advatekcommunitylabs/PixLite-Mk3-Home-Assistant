# Marketplace release checklist

- Compare the installable tree with the tested files using the [release guard](marketplace.md#release-target-check). Confirm the manifest version matches the proposed tag.
- Verify clean installation, restart, upgrade and rollback in an isolated Home Assistant instance. Confirm saved controllers, entity IDs, custom names and disabled entities survive. Record which installer and revision were tested.
- Run both Marketplace validation and Hassfest on the exact source revision. Do not ignore checks.
- Publish a full GitHub release after both jobs pass. Verify the release tag, archive contents and installation from the public repository link.
- Follow the [catalogue submission guide](https://contributors.home-assistant.io/marketplace/guides/catalog/). Include links to the full release and both successful validation jobs. Confirm catalogue inclusion separately.
