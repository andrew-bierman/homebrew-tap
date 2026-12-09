class Abacus < Formula
  desc "TUI/CLI cockpit for coding agents, tasks, leases, queues and board"
  homepage "https://github.com/andrew-bierman/abacus"
  license "GPL-3.0-or-later"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.0/abacus_0.21.0_darwin_arm64.tar.gz"
      sha256 "0f3072e0862cb0d3fd91246bf5b6abde1a85c552c105536823220e8448ab8acc"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.0/abacus_0.21.0_darwin_amd64.tar.gz"
      sha256 "d54d8c61b508d8938219202626c32d694bc041eecb59f4056cff97abf9fb61ba"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.0/abacus_0.21.0_linux_arm64.tar.gz"
      sha256 "774da699425488e10690c956361304fa80c182efbad0b678bd41759855affae9"
    else
      url "https://github.com/andrew-bierman/abacus/releases/download/v0.21.0/abacus_0.21.0_linux_amd64.tar.gz"
      sha256 "8674998b5a6803ed4564581888bf569ec386803249cfdb5c62da72e45ced412a"
    end
  end

  def install
    bin.install "abacus"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/abacus version")
  end
end
