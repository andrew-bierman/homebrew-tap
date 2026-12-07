cask "abacus-app" do
  version "0.14.0"
  sha256 "efbce7c49801673ded2f3893f1a30f1154648d065e31d486b3b535f48abd6a90"

  url "https://github.com/andrew-bierman/abacus/releases/download/v#{version}/Abacus-#{version}-arm64.dmg"
  name "Abacus"
  desc "Native Mac app for the abacus agent-fleet cockpit"
  homepage "https://github.com/andrew-bierman/abacus"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on macos: ">= :sequoia"

  app "Abacus.app"

  caveats "Apple silicon only. The matching abacus engine is inside the app."
end
