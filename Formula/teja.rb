class Teja < Formula
  desc "Dynamic macOS window tiler built on Hammerspoon and SwiftUI"
  homepage "https://github.com/andrew-bierman/teja"
  url "https://github.com/andrew-bierman/teja/archive/refs/tags/v0.7.0.tar.gz"
  sha256 "1183ed7211205ce3956b938f2cf4703095d062d2f64f7e5fddd70c92d18dd81e"
  license "MIT"

  depends_on :macos

  preserve_rpath

  def install
    system "sh", "build-settings.sh"
    libexec.install "init.lua", "runtime.lua", "layout.lua", "rules.lua",
                    "session.lua", "settings.lua", "tinycast.lua", "VERSION", "integrations", "bin"
    (libexec/".build").mkpath
    cp_r ".build/Teja Settings.app", libexec/".build/Teja Settings.app"
    bin.install_symlink libexec/"bin/teja"
  end

  def caveats
    <<~EOS
      To load Teja in Hammerspoon, add this line to ~/.hammerspoon/init.lua:
        dofile("#{opt_libexec}/init.lua")

      For a copy that updates itself (from 0.5.0), run this once, then brew uninstall teja:
        teja autoupdate on

      Ensure Hammerspoon has Accessibility permission in System Settings, then run:
        teja reload

      Tinycast script commands (Settings → Commands → Import Raycast Scripts):
        #{opt_libexec}/integrations/tinycast
    EOS
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/teja --version")
  end
end
