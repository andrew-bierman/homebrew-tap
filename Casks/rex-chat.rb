cask "rex-chat" do
  version "0.7.0"
  sha256 "d05593627dfc437c7deb97569ed38de6f2d01a7a5360d5863d42f3aec9030c50"

  url "https://github.com/andrew-bierman/rex-chat/releases/download/v#{version}/Rat.zip"
  name "Rat"
  desc "Chat with coding agents running in Rex"
  homepage "https://github.com/andrew-bierman/rex-chat"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on macos: :sonoma
  depends_on arch: :arm64

  app "Rat.app"

  caveats "Apple silicon only. Requires Rex and an ACP coding agent on PATH."
end
