cask "abacus-app" do
  version "0.17.0"
  sha256 "abd67d88f4ab9a371e0c88722269d8987ca95716ac256ba2bb0d5cae00c4ce68"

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
