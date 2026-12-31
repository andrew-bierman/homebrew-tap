class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.7/abacus_0.101.7_darwin_arm64.tar.gz"
      sha256 "18bebfe2a032ea2ef6ce5a4026ba7cd4e0778e7ffd6eff58a52395c0c3014830"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.7/abacus_0.101.7_darwin_amd64.tar.gz"
      sha256 "12a37507b4e6eb1bac1c3db32393849a64d06ddcf372b28a5e1277925dac70c5"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.7/abacus_0.101.7_linux_arm64.tar.gz"
      sha256 "707afb37b902b0c92b87ba8d2a4b4c465b0b43d951611c9f32a6097500d6389f"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.101.7/abacus_0.101.7_linux_amd64.tar.gz"
      sha256 "0b1298c790ac2c68027dc651158b57c0ca54faf7d560c39d99318c17d4d7bace"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
