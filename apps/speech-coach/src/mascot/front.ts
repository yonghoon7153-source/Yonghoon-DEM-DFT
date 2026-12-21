import source from "./rig/registered/front.webp";

// Share the full plate between prewarming and subsequent WebGL mounts on the no-store preview.
let pending: Promise<Blob> | undefined;
export function frontPlate() {
  return pending ??= fetch(source, { priority: "high" })
    .then(async response => {
      if (!response.ok) throw Error("Front artwork unavailable");
      return response.blob();
    })
    .catch(error => {
      pending = undefined;
      throw error;
    });
}

export { source as frontUrl };
