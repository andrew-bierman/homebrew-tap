cask "abacus-app" do
  version "0.20.5"
  sha256 "80ad9db53e40e60755b26f6c795c8b17b730bfc538a4d3d03dfbda04a4b2d6b6"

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
