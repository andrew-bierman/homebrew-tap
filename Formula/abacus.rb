class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.110.4/abacus_0.110.4_darwin_arm64.tar.gz"
      sha256 "d2ad435d2cf2e60c2d4a1fbf319b7a7abcbf62191b005f8e0ad1f76ae16b9739"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.110.4/abacus_0.110.4_darwin_amd64.tar.gz"
      sha256 "fcb7812f6375b7aa533ab59fd4f07ac0c538a0d963b57a3954604a48d9bb4108"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.110.4/abacus_0.110.4_linux_arm64.tar.gz"
      sha256 "82f31ba26fff0b1d9927cdceeadad2abb11d5e0d4d32d57ff2e4605050ab893f"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.110.4/abacus_0.110.4_linux_amd64.tar.gz"
      sha256 "c9cd3e35899d6fd2fb6fcef95a684094fc7086469c9f5d9f69e29071efbe72b8"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
