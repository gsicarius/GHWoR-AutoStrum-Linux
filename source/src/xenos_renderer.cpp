// The SDK's Xenos backend is used when NativeXRenderer is unavailable.
#include <native_x_renderer/native_x_renderer.h>
#include <rex/settings_registry.h>
#include "../native_x_renderer/src/settings.h"

namespace native_x_renderer {

rex::Result<void> RegisterSettings(rex::ISettingsRegistry& registry) {
  REX_TRY_VOID(registry.Register(GetSettings()));
  for (const auto& alias : kSettingAliases) registry.AddAlias(alias.flat, alias.scoped);
  return rex::Ok();
}

const char* Describe() { return "ReXGlue Xenos/Vulkan"; }
void RegisterModules(std::vector<rex::IModule*>&) {}
bool ToolModeRequested() { return false; }
bool Renders() { return false; }
double AspectFactor() { return 1.0; }
void ResetTemporalHistory() {}
void SetMainActivity(bool) {}
void ReplaceTexture(uint64_t, const std::filesystem::path&, float) {}
void PreloadTextureImage(const std::filesystem::path&, float) {}

}  // namespace native_x_renderer
