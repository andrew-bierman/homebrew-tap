class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.6/abacus_0.21.6_darwin_arm64.tar.gz"
      sha256 "207deb0172459bb2c92fb934b843f095e4ef187c1c9b49861cd181a246c46e6f"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.6/abacus_0.21.6_darwin_amd64.tar.gz"
      sha256 "010100ca86c8413826c579986d9a195a220bd1101a81f3bcd21800f5f49d7f5e"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.6/abacus_0.21.6_linux_arm64.tar.gz"
      sha256 "09d4673ad9b7875bcd9b18b1c274afce34fc4d16441f521229ac9740aefe8b3d"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.6/abacus_0.21.6_linux_amd64.tar.gz"
      sha256 "4d8ddf198d24a7835901833506e56d56053efe2c41085595a36080eb0338a2e4"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
