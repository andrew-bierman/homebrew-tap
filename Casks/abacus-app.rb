cask "abacus-app" do
  version "0.21.1"
  sha256 "3cf0f7a96092f4fa64093e43a5b9c44a6377534b891b636f4f7f3cd17dd85aa8"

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
