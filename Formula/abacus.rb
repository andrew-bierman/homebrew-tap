class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  version "0.12.1"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.12.1/abacus_0.12.1_darwin_arm64.tar.gz"
      sha256 "1c6714204446b446c8ac6ddd200a430dfd9f3b186cde16a054673c05971d5db1"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.12.1/abacus_0.12.1_darwin_amd64.tar.gz"
      sha256 "81e033e996ee4b7c7bfbe30211c4b7fc7b35cda8026644b542a51feb0b6723cc"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.12.1/abacus_0.12.1_linux_arm64.tar.gz"
      sha256 "d9cd732aea9bb5b185d8e9374066f4b7788dc1c713566bb22bff8338fb4795af"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.12.1/abacus_0.12.1_linux_amd64.tar.gz"
      sha256 "6660642e0465a739d29a2ee23d658ddec4a98f25f5c9133a8b51908514631224"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
