import React from 'react';
import { Modal } from 'antd';
import { ExclamationCircleOutlined } from '@ant-design/icons';

interface ConfirmDialogProps {
  title: string;
  content: string;
  onConfirm: () => void | Promise<void>;
  onCancel?: () => void;
  okText?: string;
  cancelText?: string;
  type?: 'info' | 'success' | 'error' | 'warning' | 'confirm';
}

const ConfirmDialog = {
  show: ({
    title,
    content,
    onConfirm,
    onCancel,
    okText = 'OK',
    cancelText = 'Cancel',
    type = 'confirm'
  }: ConfirmDialogProps) => {
    const config = {
      title,
      content,
      okText,
      cancelText,
      onOk: onConfirm,
      onCancel,
      icon: <ExclamationCircleOutlined />
    };

    switch (type) {
      case 'info':
        Modal.info(config);
        break;
      case 'success':
        Modal.success(config);
        break;
      case 'error':
        Modal.error(config);
        break;
      case 'warning':
        Modal.warning(config);
        break;
      default:
        Modal.confirm(config);
    }
  },

  confirm: (props: Omit<ConfirmDialogProps, 'type'>) => {
    ConfirmDialog.show({ ...props, type: 'confirm' });
  },

  delete: (props: Omit<ConfirmDialogProps, 'type' | 'okText'>) => {
    ConfirmDialog.show({ 
      ...props, 
      type: 'error',
      okText: 'Delete'
    });
  },

  warning: (props: Omit<ConfirmDialogProps, 'type'>) => {
    ConfirmDialog.show({ ...props, type: 'warning' });
  }
};

export default ConfirmDialog;