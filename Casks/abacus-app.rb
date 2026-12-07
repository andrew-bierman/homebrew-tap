cask "abacus-app" do
  version "0.18.0"
  sha256 "2223b3180b1f7cf9f9fb14bf8e584a8d45b6c3f5cbbd407aedba245734a6828e"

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
