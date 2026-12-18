class Teja < Formula
  desc "Dynamic macOS window tiler built on Hammerspoon and SwiftUI"
  homepage "https://github.com/andrew-bierman/teja"
  url "https://github.com/andrew-bierman/teja/archive/refs/tags/v0.3.0.tar.gz"
  sha256 "5c8e2b4b5a9ce9f5365f80deee7ab3d719b10010e77f433383415ba5c42343c5"
  license "MIT"

  depends_on :macos

  def install
    system "sh", "build-settings.sh"
    libexec.install "init.lua", "runtime.lua", "layout.lua", "rules.lua",
                    "session.lua", "settings.lua", "VERSION", "integrations", "bin"
    (libexec/".build").mkpath
    cp_r ".build/Teja Settings.app", libexec/".build/Teja Settings.app"
    bin.install_symlink libexec/"bin/teja"
  end

  def caveats
    <<~EOS
      To load Teja in Hammerspoon, add this line to ~/.hammerspoon/init.lua:
        dofile("#{opt_libexec}/init.lua")

      Ensure Hammerspoon has Accessibility permission in System Settings, then run:
        teja reload
    EOS
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/teja --version")
  end
end
