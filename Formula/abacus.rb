class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.17.0/abacus_0.17.0_darwin_arm64.tar.gz"
      sha256 "c5e17c2ba457aa14c1a0e3096c23bf4180a74b753f5b8cea74ac261422da4f9f"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.17.0/abacus_0.17.0_darwin_amd64.tar.gz"
      sha256 "6ee5046ea123d4adec4cf05f6eb4f3cb17f9608604cee207c9d97d14b353c4b0"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.17.0/abacus_0.17.0_linux_arm64.tar.gz"
      sha256 "4f00bd520bd234c04b6115de6eef6c89c691fc9cf8af937e2c4ed4937af32edd"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.17.0/abacus_0.17.0_linux_amd64.tar.gz"
      sha256 "fb7fa033c96e49802ec824699d4993395da5687b34bc1bc1c1e6b2b295916912"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
