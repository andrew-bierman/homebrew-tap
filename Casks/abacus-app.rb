cask "abacus-app" do
  version "0.21.3"
  sha256 "fedd440a750636d4ddbf37c43bab82e8c1207ec61aee56ce3cfccd316fa2594a"

  url "https://github.com/andrew-bierman/abacus/releases/download/v#{version}/Abacus-#{version}-universal.dmg"
  name "Abacus"
  desc "Native Mac app for the abacus agent-fleet cockpit"
  homepage "https://github.com/andrew-bierman/abacus"

  livecheck do
    url :url
    strategy :github_latest
  end

  # The app updates itself (Sparkle), so brew and the app do not fight over the version.
  auto_updates true
  depends_on macos: :sequoia

  app "Abacus.app"

  caveats "The matching abacus engine is inside the app."
end
