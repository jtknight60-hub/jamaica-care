import { Component, EventEmitter, Input, Output, ViewChild, AfterViewInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ImageCroppedEvent, ImageCropperComponent, LoadedImage, OutputFormat } from 'ngx-image-cropper';

@Component({
  selector: 'app-image-cropper-modal',
  standalone: true,
  imports: [CommonModule, ImageCropperComponent],
  template: `
    <div class="cropper-modal-backdrop" *ngIf="isOpen" (click)="onCancel()" data-testid="cropper-modal-backdrop">
      <div class="cropper-modal" (click)="$event.stopPropagation()" data-testid="cropper-modal">
        <div class="cropper-header">
          <h5 class="mb-0">
            <i class="fas fa-crop-alt me-2"></i>Crop Your Photo
          </h5>
          <button class="btn-close" (click)="onCancel()" data-testid="cropper-close-btn"></button>
        </div>
        
        <div class="cropper-body">
          <div class="cropper-container">
            <image-cropper
              #cropper
              [imageFile]="imageFile || undefined"
              [maintainAspectRatio]="true"
              [aspectRatio]="1"
              [roundCropper]="roundCropper"
              [resizeToWidth]="300"
              [resizeToHeight]="300"
              [onlyScaleDown]="true"
              [format]="outputFormat"
              [imageQuality]="80"
              (imageCropped)="imageCropped($event)"
              (imageLoaded)="imageLoaded($event)"
              (cropperReady)="cropperReady()"
              (loadImageFailed)="loadImageFailed()"
              data-testid="image-cropper">
            </image-cropper>
          </div>
          
          <div class="cropper-preview" *ngIf="croppedImage">
            <p class="preview-label">Preview</p>
            <div class="preview-image" [class.round]="roundCropper">
              <img [src]="croppedImage" alt="Preview">
            </div>
          </div>
        </div>
        
        <div class="cropper-footer">
          <button class="btn btn-outline-secondary" (click)="onCancel()" data-testid="cropper-cancel-btn">
            <i class="fas fa-times me-2"></i>Cancel
          </button>
          <button 
            class="btn btn-primary" 
            (click)="onConfirm()" 
            [disabled]="(!croppedImage && !isReady) || loading"
            data-testid="cropper-confirm-btn">
            <i class="fas" [ngClass]="loading ? 'fa-spinner fa-spin' : 'fa-check'"></i>
            <span class="ms-2">{{ loading ? 'Processing...' : 'Use This Photo' }}</span>
          </button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .cropper-modal-backdrop {
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      background: rgba(0, 0, 0, 0.7);
      display: flex;
      justify-content: center;
      align-items: center;
      z-index: 1050;
      backdrop-filter: blur(4px);
    }

    .cropper-modal {
      background: white;
      border-radius: 16px;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
      max-width: 600px;
      width: 95%;
      max-height: 90vh;
      overflow: hidden;
      animation: modalSlideIn 0.3s ease;
    }

    @keyframes modalSlideIn {
      from {
        opacity: 0;
        transform: scale(0.95) translateY(-20px);
      }
      to {
        opacity: 1;
        transform: scale(1) translateY(0);
      }
    }

    .cropper-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 1rem 1.5rem;
      border-bottom: 1px solid #e5e7eb;
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      color: white;
    }

    .cropper-header h5 {
      font-weight: 600;
    }

    .cropper-header .btn-close {
      filter: brightness(0) invert(1);
      opacity: 0.8;
    }

    .cropper-header .btn-close:hover {
      opacity: 1;
    }

    .cropper-body {
      padding: 1.5rem;
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
      align-items: center;
      max-height: calc(90vh - 140px);
      overflow-y: auto;
    }

    .cropper-container {
      width: 100%;
      max-width: 400px;
      background: #f3f4f6;
      border-radius: 12px;
      overflow: hidden;
    }

    .cropper-preview {
      text-align: center;
    }

    .preview-label {
      font-size: 0.875rem;
      color: #6b7280;
      margin-bottom: 0.5rem;
    }

    .preview-image {
      width: 100px;
      height: 100px;
      overflow: hidden;
      border: 3px solid #10b981;
      box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2);
    }

    .preview-image.round {
      border-radius: 50%;
    }

    .preview-image:not(.round) {
      border-radius: 12px;
    }

    .preview-image img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .cropper-footer {
      display: flex;
      justify-content: flex-end;
      gap: 0.75rem;
      padding: 1rem 1.5rem;
      border-top: 1px solid #e5e7eb;
      background: #f9fafb;
    }

    .cropper-footer .btn {
      padding: 0.625rem 1.25rem;
      font-weight: 500;
      border-radius: 8px;
    }

    .cropper-footer .btn-primary {
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      border: none;
    }

    .cropper-footer .btn-primary:hover:not(:disabled) {
      background: linear-gradient(135deg, #059669 0%, #047857 100%);
    }

    @media (max-width: 576px) {
      .cropper-modal {
        width: 100%;
        height: 100%;
        max-height: 100vh;
        border-radius: 0;
      }

      .cropper-body {
        max-height: calc(100vh - 140px);
      }
    }
  `]
})
export class ImageCropperModalComponent {
  @ViewChild('cropper') cropperRef!: ImageCropperComponent;
  
  @Input() isOpen = false;
  @Input() imageFile: File | null | undefined = null;
  @Input() roundCropper = true;
  @Input() outputFormat: OutputFormat = 'png';
  @Input() loading = false;
  
  @Output() cancelled = new EventEmitter<void>();
  @Output() cropped = new EventEmitter<Blob>();

  croppedImage: string = '';
  croppedBlob: Blob | null = null;
  isReady = false;

  imageCropped(event: ImageCroppedEvent) {
    console.log('Image cropped event:', event);
    if (event.base64) {
      this.croppedImage = event.base64;
    }
    if (event.blob) {
      this.croppedBlob = event.blob;
      console.log('Cropped blob size:', this.croppedBlob.size);
    }
  }

  imageLoaded(image: LoadedImage) {
    // Image loaded successfully
    console.log('Image loaded:', image);
    this.isReady = true;
  }

  cropperReady() {
    // Cropper ready
    console.log('Cropper ready');
    this.isReady = true;
  }

  loadImageFailed() {
    console.error('Image load failed');
    this.isReady = false;
    this.cancelled.emit();
  }

  onCancel() {
    this.croppedImage = '';
    this.croppedBlob = null;
    this.isReady = false;
    this.cancelled.emit();
  }

  onConfirm() {
    console.log('Confirm clicked, blob:', this.croppedBlob);
    if (this.croppedBlob) {
      this.cropped.emit(this.croppedBlob);
    } else if (this.croppedImage) {
      // Convert base64 to blob if blob is not available
      fetch(this.croppedImage)
        .then(res => res.blob())
        .then(blob => {
          console.log('Converted base64 to blob:', blob.size);
          this.cropped.emit(blob);
        })
        .catch(err => {
          console.error('Failed to convert base64 to blob:', err);
        });
    }
  }
}
