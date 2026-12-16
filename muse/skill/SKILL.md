# Remove Backgrounds With AxeBG

## Pick the right size

- Use `preview` size for a quick check of the cutout. It is 0.25MP, so judge the edges and the subject choice, not the sharpness.

- Use `full` size for the result the user will publish. Full resolution is the product, so do not ship a preview as the final image.

- Add `--bg-color FFFFFF` when the destination needs pure white, such as a marketplace listing. Omit it for a transparent PNG.

## Run the cutout

- Check the balance before a batch, and check health when a call fails for no clear reason.

- Run one image first and look at the saved result before processing the rest of a batch.

- Show the user the cutout image itself. Report the output size and credits charged from the helper JSON, and name any edge defect you can see.

## Handle failure

- Retry a 5xx once. Failed calls cost nothing, so a retry cannot double charge.

- On `insufficient_credits`, stop the batch and tell the user. Do not silently drop to preview size for final images.

- On a bad cutout, retry once with `--type` set to the real subject kind (person, product or car) before giving up.

## Available connectors

- [AxeBG](~/workspace/custom-connectors/custom.axebg/CONNECTOR.md) for health, balance and background removal calls.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [AxeBG](https://axebg.com) for getting a key and for the free web tool. Download 3 full-resolution images a day. No account, no watermark, no card.
