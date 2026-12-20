cask "abacus-app" do
  version "0.22.4"
  sha256 "34c998706219803072a872fc49388666acbffce085db6395d3e3750a06283d31"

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
