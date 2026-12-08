cask "abacus-app" do
  version "0.19.0"
  sha256 "13b2e7f8ac50b659d37b5ce9ed5a83dd4ffa0b6c4eb8aa54f8166a546586ee73"

  url "https://github.com/andrew-bierman/abacus/releases/download/v#{version}/Abacus-#{version}-arm64.dmg"
  name "Abacus"
  desc "Native Mac app for the abacus agent-fleet cockpit"
  homepage "https://github.com/andrew-bierman/abacus"

  livecheck do
    url :url
    strategy :github_latest
  end

  # The app updates itself (Sparkle), so brew and the app do not fight over the version.
  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "Abacus.app"

  caveats "Apple silicon only. The matching abacus engine is inside the app."
end
