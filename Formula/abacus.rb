class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.6/abacus_0.20.6_darwin_arm64.tar.gz"
      sha256 "36fcb1b4d67e1f39e90a8300df2613d21ecf77ba898e32074ee6b3d951599ab2"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.6/abacus_0.20.6_darwin_amd64.tar.gz"
      sha256 "0e9f623f75f519b2a2721f96d588e486568a2c3749cb58cf720e52e3ace5c776"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.6/abacus_0.20.6_linux_arm64.tar.gz"
      sha256 "7af8e2353cb21d34ced406384bda94d2382d8a366ab21a5262fe7623b65b3dea"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.20.6/abacus_0.20.6_linux_amd64.tar.gz"
      sha256 "92831bb617ecd7b613f9e3f41cfa9b440f15b186e5d290ad41afd8e71faebfbe"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
