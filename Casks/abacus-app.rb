cask "abacus-app" do
  version "0.101.5"
  sha256 "692fe73cbe04dbced99fa0983cb341194be832b5055a6700b3bbc58abbd08c9b"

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
