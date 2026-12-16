class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.2/abacus_0.22.2_darwin_arm64.tar.gz"
      sha256 "66b936145e0544073f99de704201ec87a3f4ae8f3f797f55edd17dead259857a"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.2/abacus_0.22.2_darwin_amd64.tar.gz"
      sha256 "9c3acd5e2d5dd4209cb52e03e71a4b3efe897e1b192d899cdd301a5043439e45"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.2/abacus_0.22.2_linux_arm64.tar.gz"
      sha256 "43ed496f91a3d7ebce4d8fa6963e8d1b774083283e8addb278ccb614067f3a2d"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.2/abacus_0.22.2_linux_amd64.tar.gz"
      sha256 "18ac9272cb7e9e5858c0ae11dde736a2c1aeb29b663d2807bf24abfb34143d60"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
