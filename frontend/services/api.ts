export const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8001";

export async function transcribeAudio(formData: FormData) {
  const response = await fetch(`${apiBase}/transcribe`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Transcription request failed with status ${response.status}`);
  }

  return (await response.json()) as { transcript: string };
}
