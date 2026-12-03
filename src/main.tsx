if (import.meta.env.VITE_ENABLE_HOSTED === "true" && location.pathname !== "/local") {
  void import("./Hosted");
} else {
  void import("./LocalWorkspace");
}
