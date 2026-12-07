// V2 plugin API is intentionally isolated from V1.
import { Plugin } from '@opencode/plugin';
export default Plugin.define({
  id: 'skill-prompt-architect-hook',
  async setup(ctx) {
    await ctx.session.hook('prompt', async event => {
      const prompt = event?.prompt;
      if (!prompt || typeof prompt.text !== 'string') return;
      // Skip mentions/attachments: no modification of their positional metadata.
      if (prompt.files?.length || prompt.agents?.length || prompt.skills?.length) return;
      const original = prompt.text;
      const extra = await activation(original, 'prompt');
      if (extra && prompt.text === original) prompt.text = original + '\n\n---\n' + extra;
    });
  }
});
