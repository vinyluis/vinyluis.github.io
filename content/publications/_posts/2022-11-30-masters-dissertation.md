---
layout: paper
title: Estudo sobre o uso de redes adversárias generativas para transformação de contornos em imagens e síntese de imagens
abstract: "Significant advances in image processing, computer vision, and computer graphics applications were recently achieved, much due to techniques based on Generative Adversarial Networks (GANs). Among those applications we can cite super resolution, image to image translation, style transfer, picture restoration and image synthesis. In this work we study the use of GANs in contour-to-image translation and face image synthesis applications. The first task involves transforming car sketches into realistic images, and cartoon sketches into a colorized and texturized version. We analyze and discuss the use of both Pix2Pix and CycleGAN architectures in this task, performing experiments with different parameters and configurations to enhance the quality of the synthetic image. In the synthesis application, inspired by image manipulation works, we explore how to generate synthetic images of human faces using conditional GANs as autoencoders, so that they can generate latent vectors that allow image manipulation directly on the feature latent space. We tested many combinations of different generators, discriminators, loss functions and training techniques to understand which elements contribute to generate better images."
paper_url: https://viniciustrevisan.com/content/portfolio/assets/masters-dissertation-web.pdf
permalink: /content/portfolio/assets/masters-dissertation.html
language: pt-BR
authors:
  - Vinícius Luis Trevisan de Souza
publication_date: "2022"
institution: Universidade Federal do ABC
document_type: Master's dissertation
pdf_full: https://viniciustrevisan.com/content/portfolio/assets/masters-dissertation.pdf
pdf_full_size: 39 MB
summary: My master’s dissertation. The first part turns sketches into images; the second uses autoencoders to manipulate and edit them.
venue: Universidade Federal do ABC
featured: true
figure:
  file: sketch-to-car.webp
  width: 980
  height: 284
  alt: Line drawings of cars, each next to the realistic image generated from it
  caption: Sketches and the images generated from them.
  diagram: true
card_figure:
  file: sketch-card.webp
  width: 676
  height: 426
  diagram: true
links:
  - title: Sketch-to-image code
    url: https://github.com/vinyluis/Pix2Pix-CycleGAN
  - title: Autoencoder code
    url: https://github.com/vinyluis/Autoencoders
redirect_from:
  - /content/portfolio/computer vision/2022/11/30/masters-dissertation/
work_title: Turning sketches into images with GANs
work_type: Master’s research
section: Work
---
