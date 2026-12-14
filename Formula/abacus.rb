class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.1/abacus_0.22.1_darwin_arm64.tar.gz"
      sha256 "e3cc1d73f03544a3c6ccc23e4b185bbee080eaac648567931b843951776e4175"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.1/abacus_0.22.1_darwin_amd64.tar.gz"
      sha256 "8ca38e13450c5794e84d1dcf2894fb89ea88fe6fee46fd2e005819c30d99481e"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.1/abacus_0.22.1_linux_arm64.tar.gz"
      sha256 "a5f0265fc6a0fdc5a394477f39ecb4cc05767ba8f58578eaa95281f0d4e7f3e6"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.22.1/abacus_0.22.1_linux_amd64.tar.gz"
      sha256 "94245570ed9eae589939f74715cbb8e345836e6a61e9dc0a4c4f1071d459e50a"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
