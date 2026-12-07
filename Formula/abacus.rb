class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.18.0/abacus_0.18.0_darwin_arm64.tar.gz"
      sha256 "0cfdf480608b1e482e35d64741af2433d885dff15bd84ee81d2c2b0bc93eaca9"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.18.0/abacus_0.18.0_darwin_amd64.tar.gz"
      sha256 "9eb4830b6a7725e8b16a93698b7e56878eca506dfd609303ee4233ec79ec3461"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.18.0/abacus_0.18.0_linux_arm64.tar.gz"
      sha256 "9dcac2cc0d6f29ccf536524e44e85957c898a291bcad70f2c40b0c2f64b23df8"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.18.0/abacus_0.18.0_linux_amd64.tar.gz"
      sha256 "6a61eae33fd223dcd068c2c31c8f11aa89aa869f625c87338a0ad50144f1be73"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
