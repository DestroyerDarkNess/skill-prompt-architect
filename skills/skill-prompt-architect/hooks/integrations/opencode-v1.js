// V1: edit only a single genuine text part; preserve every other part.
export const SkillPromptArchitectHook = async () => ({
  'chat.message': async (_input, output) => {
    if (output?.message?.role !== 'user' || !Array.isArray(output.parts)) return;
    const parts = output.parts.filter(p => p?.type === 'text' && !p.synthetic && !p.ignored);
    // No guesswork with multipart text or attachment mention offsets.
    if (parts.length !== 1 || output.parts.length !== 1) return;
    const part = parts[0], original = part.text;
    const extra = await activation(original, 'chat.message');
    if (extra && part.text === original) part.text = original + '\n\n---\n' + extra;
  }
});
